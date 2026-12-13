"""Build a document-local issue graph from raw passages, without annotations."""

import hashlib
import json
import re
import zipfile
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
from selfgraph import Extraction, SelfGraph
from selfgraph.stores._local import LocalHydraDBStore

DATA = Path("data")
URL = "https://stanfordnlp.github.io/contract-nli/resources/contract-nli.zip"
SHA = "e03fc77bbf8b53e2976a250e81d8a294bc3d5e5fb014521e477dee9340d6287b"
# A provision can concern several issues. A shared issue connects distant clauses.
ISSUES = {
    "reverse": r"reverse.engineer|disassembl|decompil",
    "disposal": r"destr(?:oy|uction)|return(?:ed|ing)?\b|eras(?:e|ure)|expung",
    "archive": r"retain|archiv|back.up|backup|retention|record.keeping",
    "ownership": r"licen[sc]|title|property of|proprietary rights|grant.{0,30}right",
    "negotiations": r"fact that|existence of|status of|terms of this|negotiations|discussions (?:are|have)",
    "scope": r"business|financial|technical|commercial|marketing|customer|pricing|trade secret",
    "marking": r"mark(?:ed|ing)|designat|identif|label|stamp|legend",
    "oral": r"oral|verbally|verbal |visual|tangible|form or medium|in writing",
    "survival": r"surviv|terminat|expir|years? (?:after|from|following)|perpetu|thereafter|remain in (?:force|effect)",
    "development": r"independent|developed without",
    "recruiting": r"solicit|recruit|hire|induce.{0,40}employ",
    "advisors": r"representative|consultant|advis[eo]r|attorney|accountant|agent\b|agents\b|contractor",
    "copies": r"cop(?:y|ies|ied|ying)|reproduc|duplicat",
    "compulsion": r"court|judicial|subpoena|compell|required by law|legal process|governmental|regulatory",
    "notice": r"notif|notice|inform.{0,12}disclos|protective order",
    "thirdparty": r"third.part|third person|another source|other source",
    "employees": r"employee|personnel|staff|officer|need.to.know|director",
    "purpose": r"solely|only for|other than|except for|limited to|for the purpose|exclusive(?:ly)? for",
}
ROUTES = {
    "nda-11": ["reverse"],
    "nda-16": ["disposal"],
    "nda-15": ["ownership"],
    "nda-10": ["negotiations"],
    "nda-2": ["scope"],
    "nda-1": ["marking", "oral"],
    "nda-19": ["survival"],
    "nda-12": ["development"],
    "nda-20": ["archive", "disposal"],
    "nda-3": ["oral", "marking"],
    "nda-18": ["recruiting"],
    "nda-7": ["advisors", "employees"],
    "nda-17": ["copies"],
    "nda-8": ["compulsion", "notice"],
    "nda-13": ["thirdparty"],
    "nda-5": ["employees", "advisors"],
    "nda-4": ["purpose"],
}


def dataset(split):
    DATA.mkdir(exist_ok=True)
    path = DATA / "nda.zip"
    if not path.exists():
        urlretrieve(URL, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected ContractNLI archive")
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read(f"contract-nli/{split}.json"))


def passages(doc):
    return [doc["text"][a:b] for a, b in doc["spans"]]


class ClauseExtractor:
    async def extract(self, document):
        entities, edges = {}, []

        def add(key, kind):
            entities[key] = dict(
                id=kind.lower() + ":" + key.lower(), type=kind, name=key
            )
            return entities[key]["id"]

        root = add("agreement", "Agreement")
        parent = None
        for line in document.text.splitlines():
            if not re.match(r"^S\d+ ", line):
                continue
            key, text = line.split(" ", 1)
            item = re.match(r"^(?:\(?[a-zA-Z0-9ivx]+[.)]|[•–-])\s+", text)
            if parent and item:
                edges.append(
                    dict(
                        from_entity=add(key, "Clause"),
                        type="GOVERNED_BY",
                        to_entity=add(parent, "Clause"),
                    )
                )
            elif not item:
                parent = None
            if text.endswith(":"):
                parent = key
            for topic, pattern in ISSUES.items():
                if re.search(pattern, text, re.I):
                    if topic not in entities:
                        edges.append(
                            dict(
                                from_entity=root,
                                type="COVERS",
                                to_entity=add(topic, "Issue"),
                            )
                        )
                    edges.append(
                        dict(
                            from_entity="issue:" + topic,
                            type="CITED_IN",
                            to_entity=add(key, "Clause"),
                        )
                    )
        return Extraction(entities=list(entities.values()), relations=edges)


async def index(spans):
    text = "\n".join(f"S{i} {' '.join(s.split())}" for i, s in enumerate(spans))
    namespace = (
        "nda" + hashlib.sha256(("v2" + text + str(ISSUES)).encode()).hexdigest()[:20]
    )
    store = LocalHydraDBStore(str((DATA / "node").resolve()), start=True)
    async with SelfGraph(
        store=store, namespace=namespace, extractor=ClauseExtractor(), level="light"
    ) as graph:
        await graph.insert.text(text, source_id=namespace)
        result = await graph.neighbors(
            "agreement:agreement", depth=3, direction="out", limit=3000
        )
        if result.truncated:
            raise ValueError("Incomplete graph")
        links = [
            (r.from_entity.split(":")[1], int(r.to_entity.split(":s")[1]))
            for r in result.relations
            if r.type == "CITED_IN"
        ]
        parents = {
            int(r.from_entity.split(":s")[1]): int(r.to_entity.split(":s")[1])
            for r in result.relations
            if r.type == "GOVERNED_BY"
        }
        return sorted(links), parents


def rank(sim, links, topics, parents):
    order = np.argsort(-sim, kind="stable").tolist()
    first = order[0]
    near = list(
        dict.fromkeys(
            [first] + [i for i in (first - 1, first + 1) if 0 <= i < len(sim)] + order
        )
    )[:3]
    weight = np.zeros(len(sim))
    for topic, i in links:
        if topic in topics:
            weight[i] += 0.15 if topic == topics[0] else 0.055
    direct = np.argsort(-(sim + weight), kind="stable").tolist()[:3]
    for i in direct[:2]:
        if i in parents and weight[i] > 0:
            weight[parents[i]] += 0.19
    graph = np.argsort(-(sim + weight), kind="stable").tolist()[:3]
    return dict(vector=order[:3], nearby=near, direct=direct, graph=graph)


async def trial(split, count):
    from fastembed import TextEmbedding
    import time

    db = dataset(split)
    labels = db["labels"]
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=3)
    queries = np.array(
        list(model.query_embed([v["hypothesis"] for v in labels.values()]))
    )
    output = DATA / split
    output.mkdir(exist_ok=True)
    scores = []
    for doc in db["documents"][:count]:
        start = time.perf_counter()
        spans = passages(doc)
        links, parents = await index(spans)
        elapsed = time.perf_counter() - start
        path = output / f"{doc['id']}.npy"
        if not path.exists():
            np.save(path, np.array(list(model.passage_embed(spans))))
        vectors = np.load(path)
        rows = {}
        for key, q in zip(labels, queries, strict=True):
            ranks = rank(vectors @ q, links, ROUTES[key], parents)
            rows[key] = ranks
            gold = set(doc["annotation_sets"][0]["annotations"][key]["spans"])
            if gold:
                scores.append(
                    [len(gold.intersection(top)) / len(gold) for top in ranks.values()]
                )
        (output / f"{doc['id']}.json").write_text(
            json.dumps(dict(links=links, parents=parents, rows=rows, seconds=elapsed))
        )
        print(
            doc["id"],
            len(links),
            round(elapsed, 2),
            len(scores),
            np.mean(scores, axis=0),
            flush=True,
        )


if __name__ == "__main__":
    import asyncio
    import sys

    asyncio.run(trial(sys.argv[1], int(sys.argv[2])))
