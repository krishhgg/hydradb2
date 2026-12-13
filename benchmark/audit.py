"""Fail before indexing or spending if the reference split changes."""

import pyarrow.parquet as pq
from poc.archive import examples, fetch


def audit():
    official = pq.read_table(fetch("official.parquet")).to_pylist()
    test = examples("test")
    if len(official) != 1118:
        raise ValueError("Unexpected official split length")
    titles = set()
    for n, (row, raw) in enumerate(zip(official, test, strict=True), 1):
        context = [title for title, _ in raw["context"]]
        if (row["question"], row["answer"], row["context"]["title"]) != (
            raw["question"], str(raw["answer"]), context
        ):
            raise ValueError(f"Reference mismatch on row {n}")
        titles.update(t.casefold() for t in context)
    dev = examples("dev")
    if any(t.casefold() in titles for row in dev for t, _ in row["context"]):
        raise ValueError("Development and test source titles overlap")
    print(f"Verified {len(test)} questions, answers and title pairs. "
          f"{len(dev)} development questions have disjoint source titles.")


if __name__ == "__main__":
    audit()
