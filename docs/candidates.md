# Five candidates

Source and download checks on December 12, 2026, 12:55 to 12:59 AM PST. The same two questions apply to each candidate. Can the official split isolate what disappears without the links? Would a buyer pay for the resulting decision? All buyer claims below are hypotheses.

## A. Proviso, NDA exceptions

Procurement counsel must decide whether a vendor can develop something independently. Manual search misses an introductory exclusion. [Ironclad already matches playbook rules](https://ironcladapp.com/resources/articles/retrieve-then-verify-how-ironclads-ai-matches-playbook-rules-to-long-contracts), including indirect obligations. [Deloitte's agreement survey](https://assets.ctfassets.net/3fcisxc3a6xz/018ISVjXXQoh65gMZKdwdU/3a32298c8588a952074053908d6e6f86/en-gb_Deloitte_2024_report.pdf#page=17) documents rework, without proving demand here. Show NDA 6 in [ContractNLI](https://stanfordnlp.github.io/contract-nli/). SelfGraph links issues and enumerated terms to their governing clause. HydraDB returns typed paths. At 2,091 questions, graph accuracy beat vectors but fell six correct answers below issue matching. Citation completeness improved. A legal team could pay to reduce missed exceptions, but incumbents can reproduce the rule with a parser. No second round of tuning on the exposed test.

## B. Date desk, historical affiliations

A copy editor must verify which job someone held when a story happened. Browser search finds the latest office or a nearby date. [The Verification Handbook](https://s3.eu-central-1.amazonaws.com/datajournalismcom/handbooks/Verification-Handbook-2.pdf#page=50) explicitly lists dates for review. [Full Fact](https://fullfact.org/world/arab-fact-checking-lessons-from-partners-in-middle-east/) describes monitoring automation. Date desk would instead show the source before and after a role change. Link paragraph, dated event and predecessor in HydraDB using SelfGraph. Evaluate [TimeQA human hard](https://github.com/wenhuchen/Time-Sensitive-QA) on all 989 questions, with human training data for development. The benchmark provides the real article. Ignore idx codes, from and end annotations. Compare with simple date distance. Would a newsroom pay for fewer corrections? General news budgets and free find-in-page are risks. Approximate years cannot establish precise months.

## C. Sourcepair, editorial source checks

A reference editor checking a biographical claim must find the named subject, then the person or work mentioned by that source. Keyword search and [Graphiti hybrid search](https://github.com/getzep/graphiti/blob/v0.32.1/graphiti_core/search/search_config_recipes.py) are credible alternatives. Use SelfGraph to extract a literal article mention with a character offset. Query a typed HydraDB neighborhood from a dense hit. Show both sources and let the editor inspect the phrase that caused the second retrieval. Compare against the same two-passage budget, title search, shuffled links and a text-only second search.

[MoreHopQA](https://huggingface.co/datasets/alabnii/morehopqa) has 1,118 human-verified official test questions. The authors supply both gold passages, so retrieving over all deduplicated passages is a custom open-book extension. No native retrieval leaderboard claim. Exclude questions, pairings, decompositions and answers from the index. There are 338 unverified rows with no shared test title for development. An archive publisher could pay to shorten verification time. Letter-counting questions are poor proxies for professional demand. A small paired corpus can make title links artificially easy. Stress it with independent distractors and test a fresh real archive.

## D. Filing reconciliation

An equity analyst needs the rows behind a reported change. A spreadsheet already handles arithmetic. Nested labels and repeated periods make it easy to copy the wrong row. [FinQA](https://github.com/czyssrs/FinQA) provides 883 development and 1,147 public test items. Link metric, year, unit and total in SelfGraph and traverse sibling periods in HydraDB. Show source rows before division. A research lead might pay for fewer spreadsheet checks. A header-aware row index can erase the gain. The data are short excerpts and the execution scorer can punish correct retrieval for arithmetic errors. Compare with full table context before proceeding.

## E. Research methods audit

An evidence synthesis team checks which experiment supports a paper's conclusion. [A comparison of Elicit with human reviewers](https://pubmed.ncbi.nlm.nih.gov/41019842/) points to verification needs, not validation on NLP papers. [QASPER](https://allenai.org/data/qasper) has 1,451 test questions across 416 papers. Traverse table references and section headings to connect claims to experiments. Show the method paragraph beside the result. A research librarian might pay for repeatable audits. Missing figures and free-form evaluation confound the test. Section-aware search or Elicit may suffice.

## Shared engineering hurdle

All candidates can use December's [SelfGraph entity retrieval](https://github.com/hydra-db/selfgraph/releases/tag/v0.3.0) over HydraDB 0.5.0 to fetch typed neighbors locally. A database brand is not an ablation. Charge each method for the sources its reader sees, remove links, and give the simplest relevant alternative the same text. Never use test metadata to construct an edge. Independent rankings follow before experiments.

## Independent reviews and exchange, 1:00 AM PST

The skeptical worker ranked D, B, C, E, A. The defender ranked B, D, E, A, C. They read each other's objections after submitting. The worker kept D first for its buyer but conceded a full table could end the case. The defender retained B because its questions require dates, while 272 of 883 FinQA development questions need only a single row and 198 need prose alone. Both required a strong flat control. The worker proposed five points over vectors and three over the best control on 100 examples. The defender preferred three and two on at least 200. We chose 200 and the stricter margin on the evidence screening task to avoid a paid run on a weak retrieval result.

Park A as the intact reference. E needs reliable table extraction and a new evaluation of non-extractive answers. C has a custom retrieval setting and weak editorial fit for puzzle questions. Reopen C only if both stronger workflow candidates fail, and then test an independent corpus with distractors. The commercial challenge still requires two recurring user examples and a buyer prepared to discuss a paid pilot. No customer outreach authorized.

## Second review of C, December 12 at 1:04 AM PST

The original archive buyer did not explain the arithmetic and wordplay. A quiz publisher does. [Water Cooler Trivia](https://www.watercoolertrivia.com/jobs) pays writers per question. [Trivia Warehouse](https://triviawarehouse.com/pages/how-we-write-trivia) describes verification. [Jeopardy's research team](https://www.jeopardy.com/jbuzz/cast-crew/what-it-takes-be-jeopardy-researcher) records sources and rechecks clues. [An alternate answer changed a contestant's opportunity](https://origin2.jeopardy.com/jbuzz/streaker-updates/rare-scenario-when-contestant-returns). Finding two texts cannot rule out alternate answers. [QuizRunners](https://quizrunners.com/products/weekly-subscription) sells a weekly package, which establishes a market for content, not this tool. [Factiverse](https://www.factiverse.ai/solutions/text) already checks facts. A useful difference would be giving the second editor the exact phrase that led to another source and letting them challenge the proposed answer.

An independent defender proposed testing title-disjoint data and timing 40 real clues with editors. The skeptic asked why a publisher would pay when writers supply references and a calculator. They required harder distractors and a joint correctness check. Both require reporting custom retrieval, including failures. Use the HotpotQA validation archive for similar titles. Do not describe Wikipedia excerpts as independent corroboration. Keep the purchase and time-saving claims unverified.
