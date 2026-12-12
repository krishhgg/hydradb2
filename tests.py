import asyncio
from selfgraph import ParsedDocument
import numpy as np
from evidence import ClauseExtractor, rank
from judge import price, prompt


def test_structural_edge():
    result = asyncio.run(
        ClauseExtractor().extract(
            ParsedDocument(
                media_type="text/plain",
                text="S0 Exclusions:\nS1 (a) independently developed\nS2 Other terms",
            )
        )
    )
    edges = {(e.from_entity, e.type, e.to_entity) for e in result.relations}
    assert ("clause:s1", "GOVERNED_BY", "clause:s0") in edges
    assert ("issue:development", "CITED_IN", "clause:s1") in edges
    assert not any(x[0] == "clause:s2" for x in edges)


def test_budget_and_ablation():
    scores = np.array([0.31, 0.43, 0.45, 0.46, 0.47])
    result = rank(scores, [("development", 1)], ["development"], {1: 0})
    assert result["vector"] == [4, 3, 2]
    assert result["direct"] == [1, 4, 3]
    assert result["graph"] == [1, 0, 4]
    assert all(len(set(v)) == 3 for v in result.values())
    assert rank(scores, [], [], {})["graph"] == result["vector"]


def test_reader():
    assert "hidden" not in prompt("test", ["hidden", "visible"], [1])
    assert price(1000000, 0) == 8
    assert price(1000000, 1000000, 1000000) == 40.4


def test_invalid_counts_as_error():
    from report import parse

    assert parse(dict(status="incomplete", answer="E 1")) == ("Invalid", [])
    assert parse(dict(status="completed", answer="E 2 3")) == ("Entailment", [1, 2])
    assert parse(dict(status="completed", answer="E 4")) == ("Invalid", [])


def test_standalone_demo(tmp_path, monkeypatch):
    import build
    import shutil
    from pathlib import Path

    shutil.copytree("web", tmp_path / "web")
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    Path("data/review.json").write_text('{"sample":"</script>"}')
    build.build()
    output = Path("Proviso.html").read_text()
    assert 'src="review.js"' not in output and 'src="app.js"' not in output
    assert "window.reviewData=" in output and r"\u003c/script>" in output


def test_summary_contract():
    from report import summarize
    import pytest

    with pytest.raises(ValueError):
        summarize([{"answers": {}}])


def test_screens_never_create_answers_at_passage_boundaries():
    from poc.screen import score

    rows = [("Intro", "New"), ("City", "York was founded")]
    assert not score("time", {"targets": ["New York"]}, rows, [0, 1])
    assert score("time", {"targets": ["York"]}, rows, [0, 1])
    assert not score("time", {"targets": [""]}, rows, [0, 1])


def test_every_filing_row_carries_its_header():
    from poc.screen import score

    data = {"qa": {"gold_inds": {"table_0": "header"}}}
    rows = [("table_1", "2021  $50"), ("text_0", "commentary")]
    assert score("fin", data, rows, [0])
    assert not score("fin", data, rows, [1])
