"""Long article sensitivity and warm, materialized retrieval timing."""

from pathlib import Path
from time import perf_counter
import json
from statistics import mean
import numpy as np
from fastembed import TextEmbedding
from .reader import inputs
from .pairs import embed, other_title, adjacency
from .archive import words
from .mentions import mentions


def measure():
    rows, run = inputs()
    docs = run["docs"]
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=4)
    titles = [t for t, s in docs]
    embeddings = embed(model, [t + "\n" + s for t, s in docs])
    queries = [x["question"] for x in rows]
    qvecs = embed(model, queries, True)
    sections = []
    source = []
    # Overlap 32 tokens and account for title tokens in each model window.
    tok = model.model.tokenizer
    tok.no_truncation()
    tok.no_padding()
    for i, (t, s) in enumerate(docs):
        ids = tok.encode(s, add_special_tokens=False).ids
        width = 500 - len(tok.encode(t, add_special_tokens=False).ids)
        if width <= 32:
            raise ValueError("Unexpectedly long title")
        for start in range(0, max(len(ids), 1), width - 32):
            source.append(i)
            sections.append(
                t
                + "\n"
                + (s if len(ids) <= width else tok.decode(ids[start : start + width]))
            )
            if start + width >= len(ids):
                break
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=4)
    vectors = embed(model, sections)
    scores = qvecs @ vectors.T
    hits = 0
    for r, v in zip(rows, scores, strict=True):
        maxima = np.full(len(docs), -np.inf)
        np.maximum.at(maxima, source, v)
        ids = other_title(np.argsort(-maxima, kind="stable"), titles)
        hits += sorted(titles[i] for i in ids) == sorted(t for t, s in r["context"])
    diagnostic = dict(
        windows=len(sections),
        full_window_hits=hits,
        n=len(rows),
        title_recall=hits / len(rows),
    )
    Path("results/windows.json").write_text(json.dumps(diagnostic, indent=2) + "\n")
    print(diagnostic)
    edges = {(a, b): (s, e) for a, b, s, e in run["edges"]}
    if mentions(docs) != edges:
        raise RuntimeError("Mention mismatch")
    links = adjacency(edges)
    terms = [words(t) for t in titles]
    list(model.query_embed(queries[:4]))
    start = perf_counter()
    list(model.query_embed(queries))
    encoding = (perf_counter() - start) / len(queries)
    times = {}
    for arm in ("vector", "graph", "second", "title"):
        samples = []
        for row, q, ranks in zip(rows, qvecs, run["ranks"], strict=True):
            start = perf_counter()
            sim = embeddings @ q
            if arm != "vector":
                tokens = words(row["question"])
                sim = sim + 0.16 * np.array(
                    [len(t & tokens) / max(len(t), 1) for t in terms]
                )
                seed = int(np.argmax(sim))
                if arm == "graph":
                    for i in links[seed]:
                        sim[i] += 0.33
                elif arm == "second":
                    sim += 0.55 * (embeddings @ embeddings[seed])
                sim[seed] = 10
            pick = other_title(np.argsort(-sim, kind="stable"), titles)
            samples.append(perf_counter() - start)
            if pick != ranks[arm]:
                raise ValueError(f"Timing path diverged for {arm}")
        times[arm] = mean(samples) + encoding
    Path("results/quiz-timing.json").write_text(
        json.dumps(dict(query_batch_mean=encoding, warm=times), indent=2) + "\n"
    )


if __name__ == "__main__":
    measure()
