"""Score every official pair. Expose source IDs and measured receipts to the reader."""

import json
import re
import sys
from pathlib import Path
from statistics import mean, median
from collections import defaultdict
import numpy as np
from judge import CHOICES, DATA, history, jobs, dataset, passages, price
from evidence import ROUTES

ARMS = ("vector", "direct", "graph")


def parse(row):
    match = re.fullmatch(r"([ECN])(?:[ ,]+[123]){0,3}[.]?", row["answer"].strip())
    if row["status"] != "completed" or not match:
        return "Invalid", []
    refs = [int(v) - 1 for v in re.findall("[123]", row["answer"])]
    return CHOICES[match[1]], refs


def assemble(count, receipt):
    db = dataset("test")
    assert len(db["documents"]) == 123 and len(db["labels"]) == 17
    documents = {}
    for doc in db["documents"][:count]:
        data = json.loads((DATA / "test" / f"{doc['id']}.json").read_text())
        documents[doc["id"]] = dict(
            id=doc["id"], name=doc["file_name"], spans=passages(doc), **data, answers={}
        )
    used = {}
    for ident, _, doc, key, arm in jobs("test", count):
        record = receipt[ident]
        pred, refs = parse(record)
        source = documents[doc["id"]]
        truth = doc["annotation_sets"][0]["annotations"][key]
        item = source["answers"].setdefault(
            key, dict(gold=truth["choice"], evidence=truth["spans"])
        )
        cost = price(record["inputs"], record["outputs"], record["cached"])
        item[arm] = dict(
            pred=pred,
            cites=[source["rows"][key][arm][r] for r in refs],
            cost=cost,
            seconds=record["seconds"],
        )
        used[ident] = {
            k: v for k, v in record.items() if k not in ("call", "id", "cost")
        }
    return list(documents.values()), used


def summarize(docs):
    recall = defaultdict(list)
    items = []
    for doc in docs:
        if len(doc["answers"]) != 17:
            raise ValueError("Missing questions")
        for key, item in doc["answers"].items():
            items.append(item)
            gold = set(item["evidence"])
            for arm, ids in doc["rows"][key].items():
                if len(set(ids)) != 3 or min(ids) < 0 or max(ids) >= len(doc["spans"]):
                    raise ValueError("Invalid retrieval")
                if gold:
                    recall[arm].append(len(gold.intersection(ids)) / len(gold))
    summary = dict(
        questions=len(items),
        documents=len(docs),
        evidenced=len(recall["graph"]),
        recall={k: mean(v) for k, v in recall.items()},
    )
    for arm in ARMS:
        times = [x[arm]["seconds"] for x in items]
        correct = sum(x[arm]["pred"] == x["gold"] for x in items)
        summary[arm] = dict(
            correct=correct,
            complete_citations=sum(
                bool(x["evidence"])
                and x[arm]["pred"] == x["gold"]
                and set(x["evidence"]) <= set(x[arm]["cites"])
                for x in items
            ),
            accuracy=correct / len(items),
            invalid=sum(x[arm]["pred"] == "Invalid" for x in items),
            cost=mean(x[arm]["cost"] for x in items),
            mean=mean(times),
            median=median(times),
            p95=float(np.percentile(times, 95)),
        )
    delta = np.array(
        [
            mean(
                int(x["graph"]["pred"] == x["gold"])
                - int(x["vector"]["pred"] == x["gold"])
                for x in d["answers"].values()
            )
            for d in docs
        ]
    )
    sample = np.random.default_rng(42).choice(delta, (10000, len(delta))).mean(axis=1)
    summary["interval"] = np.percentile(sample, [2.5, 97.5]).tolist()
    summary["wins"] = sum(
        x["graph"]["pred"] == x["gold"] != x["vector"]["pred"] for x in items
    )
    summary["losses"] = sum(
        x["vector"]["pred"] == x["gold"] != x["graph"]["pred"] for x in items
    )
    summary["changed"] = sum(
        r["direct"] != r["graph"] for d in docs for r in d["rows"].values()
    )
    summary["structural_wins"] = sum(
        x["graph"]["pred"] == x["gold"] != x["direct"]["pred"] for x in items
    )
    summary["structural_losses"] = sum(
        x["direct"]["pred"] == x["gold"] != x["graph"]["pred"] for x in items
    )
    return summary


def export(count=123, replay=False):
    path = Path("results/receipts.json")
    receipts = json.loads(path.read_text()) if replay else history()[1]
    docs, used = assemble(count, receipts)
    summary = summarize(docs)
    timing = json.loads(Path("results/timing.json").read_text())
    for j, arm in enumerate(("vector", "graph")):
        times = [
            timing["encoding"] + timing["rank"][f"{d['id']}/{k}"][j]
            for d in docs
            for k in d["answers"]
        ]
        summary[arm]["warm_retrieval"] = mean(times)
        summary[arm]["estimated_total"] = mean(times) + summary[arm]["mean"]
    print(json.dumps(summary, indent=2))
    if count == 123:
        if len(docs) != 123 or summary["questions"] != 2091:
            raise ValueError("Incomplete split")
        Path("results/summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        if not replay:
            path.write_text(json.dumps(used, sort_keys=True, indent=1) + "\n")
    web = dict(
        summary=summary, labels=dataset("test")["labels"], routes=ROUTES, docs=docs
    )
    (DATA / "review.json").write_text(json.dumps(web))


if __name__ == "__main__":
    export(int(sys.argv[1]) if len(sys.argv) > 1 else 123, "--replay" in sys.argv)
