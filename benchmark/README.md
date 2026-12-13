# Reproduce Sourcepair

Start Docker and install uv, Node 20+ and Git. From the repository root run `make setup`, then choose one run.

* `make replay` rebuilds both indexes with SelfGraph and HydraDB. It matches the exact prompts to saved replies and recomputes scores without an API key. The live timing report stays frozen.
* `make eval` runs the same pipeline with OPENAI_API_KEY available to the runtime. Use a clean checkout for fresh inference. It also measures warm retrieval and runs the overlapping-window control. Identical prompts share a call. The ledger in data/calls.jsonl resumes previous calls. Check provider pricing and spending limits first.

[run.mk](run.mk) drives both commands. [audit.py](audit.py) checks every question, gold answer and ordered source-title pair against the pinned verified test Parquet file before retrieval. The Parquet file lacks paragraph text, so we use the same revision's source JSON. [archive.py](../poc/archive.py) verifies input hashes. The development questions exclude test source titles.

This is a custom retrieval experiment. MoreHopQA supplies both relevant passages. We pool and sort them, deduplicate exact records and add 559 similar-title HotpotQA validation records. This favors questions with explicit article mentions. Do not compare the scores to the supplied-context leaderboard. No question, grouping or answer enters [extraction](../poc/mentions.py). All [rankers](../poc/pairs.py) see the same archive. The [reader](../poc/reader.py) uses the same prompt and excerpt limits across methods. Gold answers enter scoring. All 1,118 cases count, including missing answers.

Inspect [answer metrics](../results/quiz.json), [rankings summary](../results/test-stress.json), [latency](../results/quiz-timing.json) and [window control](../results/windows.json). The web draft search uses lexical lookup over exported graph links and never enters these results.
