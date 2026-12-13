"""Time warm question encoding and matching on the materialized document indexes."""

import json
from time import perf_counter
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from evidence import DATA, dataset, ROUTES, rank


def measure():
    db = dataset("test")
    model = TextEmbedding("BAAI/bge-small-en-v1.5", threads=3)
    qs = [v["hypothesis"] for v in db["labels"].values()]
    list(model.query_embed(qs))
    start = perf_counter()
    queries = list(model.query_embed(qs))
    encoding = (perf_counter() - start) / len(qs)
    result = {}
    for doc in db["documents"]:
        base = DATA / "test" / str(doc["id"])
        info = json.loads(base.with_suffix(".json").read_text())
        vectors = np.load(base.with_suffix(".npy"))
        parents = {int(k): v for k, v in info["parents"].items()}
        for key, q in zip(db["labels"], queries, strict=True):
            start = perf_counter()
            vec = np.argsort(-(vectors @ q), kind="stable")[:3].tolist()
            vector = perf_counter() - start
            start = perf_counter()
            full = rank(vectors @ q, info["links"], ROUTES[key], parents)["graph"]
            graph = perf_counter() - start
            if vec != info["rows"][key]["vector"] or full != info["rows"][key]["graph"]:
                raise RuntimeError("Retrieval drift")
            result[f"{doc['id']}/{key}"] = [vector, graph]
    Path("results/timing.json").write_text(
        json.dumps(dict(encoding=encoding, rank=result))
    )


if __name__ == "__main__":
    measure()
