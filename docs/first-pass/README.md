# Proviso

Proviso checks 17 common NDA claims and shows the clauses behind each finding. Open the review desk on NDA 6. Paragraph 18 mentions independent development. Paragraph 14 tells you why it matters. It introduces the exclusions from confidential information.

## Run locally

Use Python 3.12, uv, Node 20+, Git and a running Docker engine on macOS or Linux. Run these commands from the project root.

```sh
make setup
make proviso-replay
open Proviso.html
```

On Linux use `xdg-open Proviso.html`. Replay downloads the [official ContractNLI archive](https://stanfordnlp.github.io/contract-nli/), the BGE model and HydraDB 0.5.0. It reruns SelfGraph ingestion, graph traversal and retrieval. It scores recorded responses by exact prompt hash. No OpenAI key is needed. A missing or changed prompt stops replay. The first run takes several minutes. The HTML file works offline and contains the public test agreements.

For fresh inference, configure OPENAI_API_KEY via Tokenstash or your runtime, then run `make proviso-eval`. A clean checkout makes paid requests. Existing local receipts resume interrupted runs. Use a fresh checkout for an independent measurement. The local ledger reserves estimated spend before each request and stops at $24.90. Keep a provider-side limit too. Actual model outputs, prices and network latency can change. Both commands write results/summary.json and Proviso.html. Only eval replaces recorded receipts and timings. Run `make pilot` for the first ten development NDAs and `make test` for the local checks.

## Check another agreement

Give the reader a UTF-8 text file with one list item per line. The default returns three local passages and their routes. The optional flag sends those excerpts to OpenAI. Use it only on material you have permission to send. SelfGraph persists the local graph under data/node. This prototype has no tenant isolation or deletion workflow.

```sh
.venv/bin/python review.py agreement.txt nda-12
.venv/bin/python review.py agreement.txt nda-12 --send-excerpts
```

The review desk uses recorded public examples. Select an agreement and issue, switch between Graph and Vector RAG, and select a citation to see it in context. Next graph miss finds a case where vector RAG alone was right. The Benchmark tab summarizes the run.

## Official test

[Results](results/summary.json) cover all 2,091 questions from 123 English NDAs. No test labels enter extraction, retrieval or model prompts. On the three-way inference task, Proviso answered 1,545 correctly (73.89%) and vector RAG answered 1,262 (60.35%). The difference was 13.53 percentage points with a paired agreement bootstrap interval of 11.43 to 15.64 points. The graph corrected 358 vector errors and introduced 75.

| Method | Accuracy | Evidence recall at 3 | Mean USD per question | Mean API seconds | Estimated warm seconds |
|---|---:|---:|---:|---:|---:|
| BGE vector RAG | 60.35% | 34.49% | 0.001918 | 1.437 | 1.440 |
| Issue matches only | 74.18% | 60.51% | 0.002132 | 1.446 | n/a |
| Proviso | 73.89% | 63.69% | 0.002119 | 1.449 | 1.452 |

Most of the gain comes from the hand-written issue vocabulary. Traversing governing clauses changed 253 prompts, fixed five answers and broke eleven. It helped reviewers gather evidence. In a follow-up analysis of 1,188 questions with labeled evidence, the number of correct answers citing every labeled span rose from 198 for vector RAG to 373 for issue matches and 416 for the full graph. Extra citations were allowed. These are descriptive results on one dataset. The experiment does not establish a speed advantage or a need for a particular database engine.

## How it works

1. Both methods use the same official span boundaries, raw text and normalized BAAI/bge-small-en-v1.5 embeddings. The vector baseline ranks every span in the selected NDA by cosine similarity. A separate top-hit plus neighbors control scored 25.61% evidence recall.
2. SelfGraph runs a custom text extractor. It links agreements to issues, issues to clauses, and list items to introductory clauses. Each document has its own namespace. SelfGraph reads three hops from HydraDB over Bolt. The program materializes those paths once per NDA for the 17 queries. The issue dictionary maps the published review questions to topics. It adds 0.15 for primary matches and 0.055 for secondary matches. Each of the first two matched hits can add 0.19 to its governing clause. These rules are specific to this playbook.
3. Both readers get three verbatim spans, the same prompt and GPT-6.3 Astra at low effort with a 96-token output ceiling. Invalid outputs count as wrong. Repeated identical prompts within a method reuse their first receipt. The issue-only control reuses the graph receipt whenever the three spans and order match. For changed prompts we ran the reader again.
4. Mean costs use [standard OpenAI prices](https://developers.openai.com/api/docs/pricing/) of $8 input, $0.40 cached input and $40 output per million tokens. Each question counts its receipt at full request cost. API timings include network time with up to 24 concurrent requests. Estimated warm times add separately measured batch query embedding and local ranking. Offline ingestion, graph materialization, passage embedding and local hardware costs are excluded. See [timing.py](timing.py) and [report.py](report.py). Accuracy uncertainty uses 10,000 document-level resamples with seed 42.

## Credits

[ContractNLI](https://stanfordnlp.github.io/contract-nli/) by Koreeda and Manning, Hitachi America, Ltd., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reader reformats spans and adds highlighting and predictions. [SelfGraph](https://github.com/hydra-db/selfgraph) and [HydraDB](https://github.com/hydra-db/hydradb) provide extraction, storage and traversal. This is a review aid. Counsel should verify each interpretation.
