"""Frozen development retrieval screens. Run from root with python -m poc.screen."""

import asyncio
import gzip
import hashlib
import json
import re
import string
import sys
from collections import defaultdict
from pathlib import Path
from urllib.request import urlretrieve
import numpy as np
from fastembed import TextEmbedding
from selfgraph import SelfGraph, Extraction
from selfgraph.stores._local import LocalHydraDBStore

ROOT = Path("data/round2")
SOURCES = {
    "time": (
        "human_train.hard.json.gzip",
        "https://raw.githubusercontent.com/wenhuchen/Time-Sensitive-QA/38b05989070c1168b2bef3d5a2656afeeba763dc/dataset/",
        "454aecd48bc5dcdcb00635706cbb53f0036ab5ec0d17cff185740eaaa2e922b3",
    ),
    "fin": (
        "fin-dev.json",
        "https://raw.githubusercontent.com/czyssrs/FinQA/0f16e2867befa6840783e58be38c9efb9229d742/dataset/",
        "a847fb7e0d61a3125a1e2909852df6b89f1ee64d2c5ff1bf689e332214deee51",
    ),
}


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def data(kind):
    ROOT.mkdir(exist_ok=True, parents=True)
    name, url, digest = SOURCES[kind]
    p = ROOT / name
    if not p.exists():
        urlretrieve(url + ("dev.json" if kind == "fin" else name), p)
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError("Source changed")
    rows = (
        [json.loads(x) for x in gzip.open(p)]
        if kind == "time"
        else json.loads(p.read_text())
    )
    return sorted(rows, key=lambda d: sha(d["context" if kind == "time" else "id"]))[
        :200
    ]


def years(t):
    return set(map(int, re.findall(r"(?<!\d)(?:1[0-9]{3}|20[0-2][0-9])(?!\d)", t)))


def normalize(t):
    return " ".join(
        re.sub(
            r"\b(a|an|the)\b",
            " ",
            t.lower().translate(str.maketrans("", "", string.punctuation)),
        ).split()
    )


def source(kind, d):
    if kind == "time":
        return [(p["title"], p["text"]) for p in d["paragraphs"]], d["question"]
    table = d["table"]
    rows = [
        (f"table_{j}", " | ".join(f"{a} {b}" for a, b in zip(table[0], row)))
        for j, row in enumerate(table[1:], 1)
    ]
    return rows + [
        (f"text_{i}", s) for i, s in enumerate(d["pre_text"] + d["post_text"])
    ], d["qa"]["question"]


class Structure:
    def __init__(self, kind):
        self.kind = kind

    async def extract(self, document):
        rows = json.loads(document.text)
        nodes = [dict(id="article:root", type="Article", name="root")]
        edges = []
        groups = defaultdict(list)
        for i, (title, body) in enumerate(rows):
            node = f"part:p{i}"
            nodes.append(dict(id=node, type="Part", name=f"p{i}"))
            edges.append(dict(from_entity="article:root", type="HAS", to_entity=node))
            dates = years(body)
            if self.kind == "time":
                if dates:
                    groups[title].append((min(dates), i))
            else:
                for y in dates:
                    groups[y].append((i, i))
                if title.startswith("table_"):
                    groups["table"].append((i, i))
        pairs = set()
        for group in groups.values():
            ids = [i for _, i in sorted(group)]
            for a, b in zip(ids, ids[1:]):
                pairs.add((a, b))
        for a, b in sorted(pairs):
            edges.append(
                dict(
                    from_entity=f"part:p{a}",
                    type="NEXT_EVENT" if self.kind == "time" else "SIBLING",
                    to_entity=f"part:p{b}",
                )
            )
        return Extraction(entities=nodes, relations=edges)


async def links(kind, rows):
    text = json.dumps(rows, ensure_ascii=False)
    st = LocalHydraDBStore(str((ROOT / "node").resolve()), start=True)
    async with SelfGraph(
        store=st,
        namespace="screen" + sha(kind + text)[:22],
        extractor=Structure(kind),
        level="light",
    ) as g:
        await g.insert.text(text, source_id="source")
        res = await g.neighbors("article:root", depth=2, direction="out", limit=4000)
        if res.truncated:
            raise ValueError("Partial graph")
        return sorted(
            (int(r.from_entity[6:]), int(r.to_entity[6:]))
            for r in res.relations
            if r.type in ("SIBLING", "NEXT_EVENT")
        )


def ordered(v):
    return np.argsort(-v, kind="stable").tolist()


def retrieve(kind, rows, q, v, pairs):
    order = ordered(v)
    top = order[0]
    near = list(
        dict.fromkeys(
            [top] + [i for i in (top - 1, top + 1) if 0 <= i < len(rows)] + order
        )
    )[:3]
    dates = years(q)
    distances = np.array(
        [min([abs(a - b) for a in dates for b in years(t)] + [1000]) for _, t in rows]
    )
    nearest = sorted(order, key=lambda i: distances[i])
    if kind == "time":
        base = v + 0.20 / (1 + distances / 4)
    else:
        words = set(re.findall(r"[a-z0-9]+", q.lower()))
        base = v + np.array(
            [
                0.2
                * len(words.intersection(re.findall(r"[a-z0-9]+", t.lower())))
                / max(1, len(words))
                for _, t in rows
            ]
        )
    plain = ordered(base)

    def expand(edges):
        score = base.copy()
        for a, b in edges:
            if a in plain[:2]:
                score[b] += 0.09
            if b in plain[:2]:
                score[a] += 0.09
        return ordered(score)[:3]

    shuffled = list(
        zip(
            [a for a, b in pairs],
            np.random.default_rng(42).permutation([b for a, b in pairs]).tolist(),
        )
    )
    return dict(
        vector=order[:3],
        adjacent=near,
        nearest=nearest[:3],
        flat=plain[:3],
        graph=expand(pairs),
        shuffle=expand(shuffled),
    )


def score(kind, d, rows, ids):
    if kind == "time":
        texts = [" " + normalize(rows[i][1]) + " " for i in ids]
        return any(
            " " + normalize(t) + " " in text
            for text in texts
            for t in d["targets"]
            if normalize(t)
        )
    found = {rows[i][0] for i in ids}
    if any(k.startswith("table_") for k in found):
        found.add("table_0")
    return set(d["qa"]["gold_inds"]) <= found


async def run(kind):
    ds = data(kind)
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=4)
    raw = [source(kind, d) for d in ds]
    qs = list(model.query_embed([q for rows, q in raw]))
    cache = {}
    out = []
    for j, ((rows, q), d, query) in enumerate(zip(raw, ds, qs, strict=True)):
        key = sha(json.dumps(rows))
        if key not in cache:
            pairs = await links(kind, rows)
            file = ROOT / (key + ".npy")
            if not file.exists():
                texts = [(t + " " + s if kind == "time" else s) or " " for t, s in rows]
                np.save(file, np.array(list(model.passage_embed(texts, batch_size=16))))
            cache[key] = pairs, np.load(file)
        pairs, matrix = cache[key]
        ranking = retrieve(kind, rows, q, matrix @ query, pairs)
        scores = {k: int(score(kind, d, rows, v)) for k, v in ranking.items()}
        if kind == "fin":
            scores["table"] = int(
                score(
                    kind,
                    d,
                    rows,
                    [i for i, r in enumerate(rows) if r[0].startswith("table_")],
                )
            )
        out.append(
            dict(
                doc=key,
                scores=scores,
                edges=len(pairs),
                eligible=kind == "fin" or score(kind, d, rows, range(len(rows))),
            )
        )
        if j % 20 == 0:
            print(kind, j, len(cache), flush=True)
    valid = [x for x in out if x["eligible"]]
    if len(out) != 200 or not valid or not sum(x["edges"] for x in out):
        raise RuntimeError("Empty screen")
    totals = {k: sum(x["scores"][k] for x in valid) for k in valid[0]["scores"]}
    best = max(("vector", "nearest", "adjacent", "flat"), key=totals.get)
    groups = defaultdict(list)
    for x in valid:
        groups[x["doc"]].append(x["scores"]["graph"] - x["scores"][best])
    arr = np.array([[sum(v), len(v)] for v in groups.values()])
    draws = arr[
        np.random.default_rng(42).integers(len(arr), size=(10000, len(arr)))
    ].sum(axis=1)
    report = dict(
        total=len(out),
        eligible=len(valid),
        documents=len(cache),
        counts=totals,
        control=best,
        interval=np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5]).tolist(),
    )
    print(report)
    Path(f"results/{kind}-screen.json").write_text(
        json.dumps(dict(summary=report, observations=out), indent=1) + "\n"
    )


if __name__ == "__main__":
    asyncio.run(run(sys.argv[1]))
