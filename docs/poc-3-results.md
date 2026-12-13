# Reject filing reconciliation

[FinQA screen](../results/fin-screen.json), 200 development questions across 152 distinct source excerpts. Graph retrieval covered all gold operands for 103, versus 124 for BGE rows with headers, 126 for nearest year, 118 for lexical plus semantic ranking, 100 for adjacent rows and 110 after shuffling graph destinations. Table alone covered 122. The document bootstrap interval against nearest year was minus 17.3 to minus 5.8 percentage points. The graph loses before arithmetic, so no paid reader or test run.

One gold header was originally unreachable by ID. The correction credits any table row containing its header, increasing BGE and graph totals by one each. The revised traversal repeated against cached embeddings. Run `.venv/bin/python -m poc.screen fin` to reproduce.
