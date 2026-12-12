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
