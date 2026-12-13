# Sourcepair

A review desk for quiz editors. The draft asks for the surname of the mother of the director of *Brenda Brave*. The film entry names Daniel Bergman. His biography names Käbi Laretei. Sourcepair follows the mention between those two records and shows the editor the exact passages before they sign off.

## Try it

[Check your own clue](https://krishhgg.github.io/hydradb2/#new) · [Explore recorded comparisons](https://krishhgg.github.io/hydradb2/)

Choose **New clue** and **Try example**, or type your own clue and proposed answer. Choose another starting article or follow a different mention to inspect the evidence. Save a decision and export the review. The browser uses keyword search over a fixed public archive and follows links exported from HydraDB. Your proposed answer highlights text and never selects sources. The **Review** tab shows recorded model comparisons. Only the benchmark runs the dense rankers and reader.

### Build locally

Start Docker and install uv, Git and Node 20 or later. Use a macOS or Linux shell in the repo root. The first run needs network access for dependencies, public datasets, the BGE model and the HydraDB image. It takes several minutes.

```sh
make setup
make replay
open Sourcepair.html
```

Use `xdg-open Sourcepair.html` on Linux. Replay requires no inference key. It rebuilds the archive, extracts links, reads them from HydraDB, ranks sources and scores the recorded replies. A missing or changed prompt fails the replay. The generated file works offline.

Start at clue 948, a hand-picked win. Switch to **Links off** and compare the second title. **Next graph miss** opens a question vector search got right and Sourcepair missed. Check the passages, add a note and export the decision. The desktop and phone views use the same measured cases. Recorded answers are fixed. Notes use browser storage where available. Export the review to keep a copy.

## Bring your own sources

```sh
.venv/bin/python -m desk.build --archive desk/example.json \
  --question 'In what year was the final flight of the launch vehicle that carried the Webb telescope?'
open Sourcepair-local.html
```

Use a JSON array of 2 to 250 records with unique titles, text and HTTPS source URLs. The [example](desk/example.json) paraphrases public NASA and ESA materials and is separate from the evaluation. By default the tool shows evidence for manual review. Add `--send-excerpts` only when the question and both excerpts may be sent to OpenAI. This requests a new answer for the graph method only. The generated HTML includes all supplied texts. The local database persists under data/round2. Do not distribute a private archive.

## Reproduce the evaluation

See the [benchmark harness](benchmark/) for the split audit, pipeline and rerun instructions. See the [technical walkthrough](docs/walkthrough.md) for the demo sequence.

Configure OPENAI_API_KEY in the runtime or via Tokenstash. Run `make eval` in a fresh checkout for new model calls. That command runs the tests, rebuilds the development and verified indexes, evaluates the reader, runs the window and timing checks, and generates the desk and recording cards. It replaces the local results. Existing paid receipts in data/calls.jsonl resume interrupted runs. Recorded benchmark receipts are used only by `make replay`. Exact output and live timings can vary. Use a provider limit. The local ledger reserves estimated cost before each call and stops at $24.90 across runs in one checkout.

[MoreHopQA](https://huggingface.co/datasets/alabnii/morehopqa) supplies two relevant passages for each question. **We changed retrieval.** We use every question and gold final answer from the official verified test. We sort and deduplicate the passages globally and add 559 [HotpotQA](https://huggingface.co/datasets/hotpotqa/hotpot_qa) validation excerpts with overlapping title words. All methods search 1,160 records with 1,159 titles. This is a custom pooled comparison, separate from the authors' supplied-context benchmark.

| Method | Answer exact match | Both titles | Correct answer and both titles | Mean USD per clue | Mean API time |
|---|---:|---:|---:|---:|---:|
| Sourcepair | 57.07% | 73.79% | 55.81% | $0.00314 | 1.45 s |
| Second dense search | 40.97% | 49.82% | 39.09% | $0.00308 | 1.42 s |
| BGE vector RAG | 35.06% | 41.77% | 33.63% | $0.00304 | 1.43 s |
| Title boost, links off | 31.04% | 35.42% | 28.44% | $0.00302 | 1.42 s |

The [1,118 paired results](results/quiz.json) show a 22.00 percentage point answer gain over vectors. A 95% interval from 10,000 bootstrap draws over 307 title pairs spans 16.06 to 27.92 points. Sourcepair fixed 299 mistakes and introduced 53. All four methods used the same GPT-6.3 Astra reader at low effort with two 160-token excerpts and a 96-token output limit. The [answer normalizer](https://github.com/Alab-NII/morehopqa/blob/main/evaluate.py) ignores case, punctuation, articles and excess spaces. We keep ambiguous and failed cases in the denominator.

### What the graph does

[SelfGraph](https://github.com/hydra-db/selfgraph) runs our [custom extractor](poc/mentions.py). It matches tokenized article titles of at least four characters against body text, stores original offsets and writes directed MENTIONS edges into [HydraDB](https://github.com/hydra-db/hydradb) 0.5.0. A two-hop SDK query materializes the archive neighborhood via Bolt. The ranker can follow a mention in either direction. It checks stored links against the original text and stops if any are missing. No question, original document pairing, decomposition or answer is available to extraction.

[The ranker](poc/pairs.py) scores all passages with BGE small English v1.5 cosine similarity. Vector selects the best two distinct titles. Title matching adds 0.16 times the fraction of title terms present in the question. The graph keeps the first hit and adds 0.33 to linked records. The second dense search instead adds 0.55 times similarity to the first hit. Shuffling destinations dropped [both-title recovery](results/test-stress.json) to 14.04%. An ordinary inverted index can implement these same links. We measured the effect of following mentions, not an engine speed advantage.

### Interpretation and cost

The corpus is unusually rich in connected articles. Even the added distractors are related Wikipedia excerpts. Matching both titles cannot prove either supporting fact. The graph can match homonyms and the reader can miss facts beyond its excerpt. [Overlapping windows](results/windows.json) raised dense retrieval from 467 to 469 complete title pairs. [Blind review notes](docs/poc-4-results.md) describe four disagreements with the key.

[Warm retrieval](results/quiz-timing.json) adds roughly 7 ms per question with batched encoding and a materialized index. Model latency includes the network. Index construction, the local machine and offline graph loading are separate. Costs use [standard rates](https://developers.openai.com/api/docs/pricing/) of $8 input, $0.40 cached input and $40 output per million tokens. Identical prompts share receipts across arms, so the 2,301 distinct reader requests cost about $6.96. The table charges each method for all its questions independently.

### Further checks

- `make test` runs unit tests and JavaScript syntax checks. With Playwright and Chromium installed, run the import example then `node desk/smoke.cjs` for the interaction checks.
- `make screens` reruns [the rejected date and finance pilots](docs/screening.md). `make proviso-replay` rebuilds [the original NDA prototype](docs/first-pass/README.md).
- [Research brief](docs/brief.md), [candidate reviews](docs/candidates.md), [decision log](docs/decision-log.md), [product recommendation](docs/recommendation.md) and [recording script](docs/pitch.md).

Data credit goes to Aizawa Lab at NII for [MoreHopQA](https://github.com/Alab-NII/morehopqa) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the [HotpotQA authors](https://hotpotqa.github.io/) and Wikipedia contributors. The local reader reformats source sentences, truncates excerpts and highlights matches. It retains original titles and full supplied passages.

## License

Sourcepair code is available under the [MIT License](LICENSE). The datasets, Wikipedia passages and third-party dependencies retain their own licenses.
