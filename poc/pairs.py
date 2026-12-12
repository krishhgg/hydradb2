"""Score retrieval independently of the short-answer reader."""

import asyncio
from collections import defaultdict
import json
from pathlib import Path
import sys
import time
import numpy as np
from fastembed import TextEmbedding
from .archive import ROOT, examples, archive, words
from .mentions import traverse
from .screen import sha


def embed(model, texts, query=False):
    path = ROOT / ("bge-" + sha(json.dumps([query, texts])) + ".npy")
    if path.exists():
        return np.load(path)
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    fn = model.query_embed if query else model.passage_embed
    vectors = np.array(list(fn([texts[i] for i in order], batch_size=16)))
    result = vectors[np.argsort(order)]
    np.save(path, result)
    return result


def adjacency(edges):
    result = defaultdict(set)
    for a, b in edges:
        if a != b:
            result[a].add(b)
            result[b].add(a)
    return result


def other_title(ranking, titles):
    a = int(ranking[0])
    b = next(int(i) for i in ranking if titles[i] != titles[a])
    return [a, b]


def methods(sim, matrix, titleterms, titles, question, links, shuffled):
    q = words(question)
    boost = np.array([len(t & q) / max(len(t), 1) for t in titleterms])
    base = sim + 0.16 * boost

    def top(scores):
        return other_title(np.argsort(-scores, kind="stable"), titles)

    flat = top(base)
    seed = flat[0]

    def expand(graph):
        expanded = base.copy()
        for i in graph.get(seed, ()):
            expanded[i] += 0.33
        expanded[seed] = 10
        return top(expanded)

    follow = base + 0.55 * (matrix @ matrix[seed])
    follow[seed] = 10
    return dict(
        vector=top(sim),
        title=flat,
        second=top(follow),
        graph=expand(links),
        shuffle=expand(shuffled),
    )


def interval(paired):
    arr = np.array([[sum(v), len(v)] for v in paired.values()])
    draws = arr[
        np.random.default_rng(42).integers(len(arr), size=(10000, len(arr)))
    ].sum(axis=1)
    return np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5]).tolist()


def score(rows, docs, ranks):
    groups = defaultdict(list)
    for x, pick in zip(rows, ranks, strict=True):
        pair = tuple(sorted(t for t, _ in x["context"]))
        groups[pair].append(
            {
                k: int(tuple(sorted(docs[i][0] for i in ids)) == pair)
                for k, ids in pick.items()
            }
        )
    rates = {
        k: sum(r[k] for group in groups.values() for r in group) / len(rows)
        for k in ranks[0]
    }
    weighted = {
        k: float(np.mean([np.mean([r[k] for r in group]) for group in groups.values()]))
        for k in rates
    }
    best = max(["vector", "title", "second"], key=rates.get)
    return dict(
        n=len(rows),
        records=len(docs),
        titles=len({t for t, s in docs}),
        pairs=len(groups),
        recall=rates,
        pair_average=weighted,
        best=best,
        interval=interval(
            {p: [r["graph"] - r[best] for r in v] for p, v in groups.items()}
        ),
    )


async def evaluate(split, stress, model):
    rows = examples(split)
    docs = archive(rows, stress)
    start = time.perf_counter()
    edges = await traverse(docs)
    print("HydraDB", len(docs), len(edges), flush=True)
    links = adjacency(edges)
    ordered = sorted(edges)
    shuffled = adjacency(
        zip(
            [a for a, b in ordered],
            np.random.default_rng(42).permutation([b for a, b in ordered]),
        )
    )
    matrix = embed(model, [t + "\n" + s for t, s in docs])
    print("Index ready", round(time.perf_counter() - start, 2), flush=True)
    queries = embed(model, [r["question"] for r in rows], True)
    titles = [t for t, _ in docs]
    terms = [words(t) for t in titles]
    ranks = [
        methods(v, matrix, terms, titles, r["question"], links, shuffled)
        for r, v in zip(rows, queries @ matrix.T, strict=True)
    ]
    summary = score(rows, docs, ranks)
    print(summary, flush=True)
    name = split + ("-stress" if stress else "-clean")
    (ROOT / (name + ".json")).write_text(
        json.dumps(
            dict(
                docs=docs,
                ranks=ranks,
                edges=[[a, b, s, e] for (a, b), (s, e) in sorted(edges.items())],
            )
        )
    )
    Path("results/" + name + ".json").write_text(json.dumps(summary, indent=2) + "\n")


async def run(split):
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=4)
    for stress in [False, True]:
        await evaluate(split, stress, model)


if __name__ == "__main__":
    asyncio.run(run(sys.argv[1]))
