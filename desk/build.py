"""Create an offline desk from the measured run or an editor's private archive."""

import argparse
import asyncio
import json
import hashlib
from pathlib import Path
from urllib.parse import urlsplit
from fastembed import TextEmbedding
import numpy as np
from poc.archive import ROOT, words
from poc.mentions import traverse
from poc.pairs import methods, adjacency
from poc.reader import excerpt, request, inputs, key
from judge import infer, history


def write(data, path):
    raw = json.dumps(data).replace("<", "\\u003c")
    code = Path("desk/app.js").read_text()
    html = Path("desk/index.html").read_text()
    if html.count("<!--bundle-->") != 1:
        raise ValueError("Missing bundle marker")
    path.write_text(
        html.replace(
            "<!--bundle-->", f"<script>const DB={raw};</script><script>{code}</script>"
        )
    )


def package(run, rows, cases, urls=None):
    docs = [
        dict(title=t, body=s, shown=excerpt(s), url=urls[i] if urls else "")
        for i, (t, s) in enumerate(run["docs"])
    ]
    for row, rank, answers in zip(rows, run["ranks"], cases, strict=True):
        for arm, answer in answers.items():
            payload = [
                row["question"],
                row.get("answer"),
                arm,
                answer["pred"],
                [docs[i] for i in rank[arm]],
            ]
            answer["revision"] = hashlib.sha256(
                json.dumps(payload, sort_keys=True).encode()
            ).hexdigest()
    return dict(
        docs=docs,
        edges=run["edges"],
        items=[
            dict(question=r["question"], gold=r.get("answer"), ranking=rank, answers=a)
            for r, rank, a in zip(rows, run["ranks"], cases, strict=True)
        ],
    )


def benchmark():
    rows, run = inputs()
    cases = json.loads((ROOT / "cases.json").read_text())
    data = package(run, rows, cases)
    data["summary"] = json.loads(Path("results/quiz.json").read_text())
    data["timing"] = json.loads(Path("results/quiz-timing.json").read_text())
    data["start"] = 947
    write(data, Path("Sourcepair.html"))


async def custom(file, q, send):
    src = json.loads(file.read_text())
    if not 2 <= len(src) <= 250:
        raise ValueError("Supply 2 to 250 references")
    if not q.strip() or len(q) > 1000:
        raise ValueError("Give one question under 1,000 characters")
    for r in src:
        if (
            not r["title"].strip()
            or len(r["title"]) > 160
            or not r["text"].strip()
            or len(r["text"]) > 12000
        ):
            raise ValueError(
                "Each entry needs a title and a passage under 12,000 characters"
            )
        link = urlsplit(r["url"])
        if link.scheme != "https" or not link.hostname:
            raise ValueError("Use HTTPS source links")
    src.sort(key=lambda x: (x["title"], x["text"]))
    docs = [(r["title"], r["text"]) for r in src]
    titles = [t for t, _ in docs]
    if len(set(titles)) != len(titles):
        raise ValueError("Disambiguate duplicate titles before import")
    paths = await traverse(docs)
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=4)
    matrix = np.array(list(model.passage_embed([t + "\n" + s for t, s in docs])))
    ranks = methods(
        matrix @ next(iter(model.query_embed(q))),
        matrix,
        [words(t) for t in titles],
        titles,
        q,
        adjacency(paths),
        {},
    )
    ranks.pop("shuffle")
    answers = {k: dict(pred="Local review") for k in ranks}
    if send:
        text = request(q, [docs[i] for i in ranks["graph"]])
        await infer([(key(text), text)], 1)
        result = history()[1][key(text)]
        answers["graph"] = dict(
            pred=result["answer"] if result["status"] == "completed" else "INCOMPLETE"
        )
    data = package(
        dict(
            docs=docs,
            edges=[[a, b, s, e] for (a, b), (s, e) in paths.items()],
            ranks=[ranks],
        ),
        [dict(question=q)],
        [answers],
        [r["url"] for r in src],
    )
    data["start"] = 0
    write(data, Path("Sourcepair-local.html"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--question", default="")
    parser.add_argument(
        "--send-excerpts",
        action="store_true",
        help="Send question and two graph excerpts to OpenAI",
    )
    a = parser.parse_args()
    if a.archive:
        asyncio.run(custom(a.archive, a.question, a.send_excerpts))
    else:
        benchmark()
