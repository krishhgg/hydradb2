"""Review one new, authorized plain-text NDA. No gold data enters the reader."""

import argparse
import asyncio
import hashlib
import re
from pathlib import Path
from fastembed import TextEmbedding
import numpy as np
from evidence import dataset, index, rank, ROUTES
from judge import MODEL, prompt, infer, history
from report import parse


async def review(path, key, send):
    spans = [
        s.strip()
        for s in re.split(r"\n+|(?<=[.!?])\s+(?=[A-Z])", path.read_text())
        if s.strip()
    ]
    if not 3 <= len(spans) <= 400 or max(map(len, spans)) > 4000:
        raise ValueError(
            "Use 3 to 400 clauses, each at most 4,000 characters. Put list items on separate lines."
        )
    label = dataset("dev")["labels"][key]["hypothesis"]
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=3)
    vectors = np.array(list(model.passage_embed(spans)))
    links, parents = await index(spans)
    ids = rank(
        vectors @ next(iter(model.query_embed(label))), links, ROUTES[key], parents
    )["graph"]
    print(label)
    text = prompt(label, spans, ids)
    citations = []
    if send:
        token = hashlib.sha256((MODEL + "graph" + text).encode()).hexdigest()
        await infer([(token, text)], 1)
        pred, citations = parse(history()[1][token])
        print(pred)
    for pos, i in enumerate(ids):
        topics = [t for t, j in links if j == i and t in ROUTES[key]]
        via = [str(j) for j in ids if parents.get(j) == i]
        route = ", ".join(topics) or (
            "governs §" + ", ".join(via) if via else "vector similarity"
        )
        print(f"\n§{i} · {route}" + (" · cited" if pos in citations else ""))
        print(spans[i])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("key", choices=sorted(ROUTES))
    parser.add_argument(
        "--send-excerpts",
        action="store_true",
        help="Send three selected clauses to OpenAI for classification",
    )
    args = parser.parse_args()
    asyncio.run(review(args.path, args.key, args.send_excerpts))
