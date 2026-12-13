"""Load the two archives. The graph builder accepts only sorted article records."""

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path("data/round2")
HF = "https://huggingface.co/datasets/"
MORE = HF + "alabnii/morehopqa/resolve/e839079eb8eb686ecf42c6d334a87964f1b90eef/data/"
FILES = {
    "official.parquet": (
        MORE.removesuffix("data/") + "verified/test-00000-of-00001.parquet",
        "07601e8faed2b67e151033f67980784f9a47d8289485378e98496d5ca28a7230",
    ),
    "with.json": (
        MORE + "with_human_verification.json",
        "41b1c31af2546f005fd699148bc1ae68968349179941f0218ef7975596489f4a",
    ),
    "without.json": (
        MORE + "without_human_verification.json",
        "fc29b38180cd7685340fbb570e0513302a54d37d1b59fc88c06a8734c2721a7f",
    ),
    "hotpot.parquet": (
        HF
        + "hotpotqa/hotpot_qa/resolve/1908d6afbbead072334abe2965f91bd2709910ab/distractor/validation-00000-of-00001.parquet",
        "c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6",
    ),
}


def fetch(name):
    ROOT.mkdir(exist_ok=True, parents=True)
    p = ROOT / name
    url, expected = FILES[name]
    if not p.exists():
        urlretrieve(url, p)
    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
        raise ValueError("Changed file: " + name)
    return p


def examples(split):
    test = json.loads(fetch("with.json").read_text())
    if split == "test":
        return test
    if split != "dev":
        raise ValueError(split)
    reserved = {t.casefold() for x in test for t, _ in x["context"]}
    return [
        x
        for x in json.loads(fetch("without.json").read_text())
        if all(t.casefold() not in reserved for t, _ in x["context"])
    ]


def words(s):
    return set(re.findall(r"\w+", s.casefold())) - {
        "in",
        "of",
        "and",
        "the",
        "a",
        "an",
        "to",
        "for",
        "on",
        "at",
        "de",
    }


def archive(rows, stress):
    pool = {(t, " ".join(s)) for x in rows for t, s in x["context"]}
    if not stress:
        return sorted(pool)
    import pyarrow.parquet as pq

    titles = {t for t, _ in pool}
    seen = {t.casefold() for t in titles}
    index = defaultdict(set)
    for r in pq.read_table(fetch("hotpot.parquet"), columns=["context"]).to_pylist():
        for t, s in zip(r["context"]["title"], r["context"]["sentences"], strict=True):
            if t.casefold() in seen:
                continue
            for w in words(t):
                index[w].add((t, " ".join(s)))
    for title in sorted(titles):
        terms = words(title)
        options = {x for w in terms for x in index[w] if x[0].casefold() not in seen}
        if options:
            selected = min(
                options,
                key=lambda x: (-len(terms & words(x[0])) / len(terms | words(x[0])), x),
            )
            pool.add(selected)
            seen.add(selected[0].casefold())
    return sorted(pool)
