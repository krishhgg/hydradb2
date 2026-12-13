# Sourcepair walkthrough

Record one take in Loom with screen, webcam and your own microphone on throughout. Put the camera in a corner clear of the passages. Close notifications and private tabs. Keep credentials and the call ledger off screen. Have the app, code and finished replay output ready.

## 0–25 seconds · The editor's decision

Open New clue and click Try example.

“I built Sourcepair for quiz editors. If the clue asks for the surname of the mother of the director of Brenda Brave, how do I check Laretei before sending the pack to print? The film credit only gets me halfway.”

## 25–55 seconds · The product

Point to the film credit, then the biography. Save a verdict and export it.

“Daniel Bergman connects these two articles. The biography names Käbi Laretei. I can hand off the text, path and decision to another editor. This browser searches the archive by keyword and follows exported links. I supplied the proposed answer. It never goes into retrieval.”

## 55–95 seconds · The implementation

Show [the extractor](../poc/mentions.py) and [the ranker](../poc/pairs.py).

“I needed links that an editor could check against the original wording. My SelfGraph extractor matches article titles in the body and records character offsets. HydraDB stores those mentions. I read the neighborhood once and follow the links in either direction. An ambiguous name can still send me to the wrong article.”

## 95–135 seconds · A fair comparison

Open Review, compare Vector RAG with Sourcepair on clue 948, then show Benchmark.

“These are recorded model answers. MoreHopQA normally gives the reader both articles. I pooled them and added 559 similar-title distractors to test retrieval. This changes the task. All four methods searched the same archive, and the same reader got two excerpts. Across the entire verified split, exact match rose from 35.1% for vectors to 57.1% with the graph. A second dense search reached 41%. Keeping title matching but removing links scored 31%. The graph run averaged about a third of a cent and 1.45 seconds of API time per question.”

## 135–165 seconds · Show a failure and the rerun

Click Review and Next graph miss. Read the actual incorrect answer. Then show [the harness](../benchmark/run.mk) and the terminal.

“The graph introduced 53 mistakes on questions the vector baseline got right. I kept those in the score and left approval with the editor. Make replay rebuilds the graph and scores recorded replies. Make eval runs inference with a key in a clean checkout. The next test is whether editors can check a pack faster without approving more bad clues.”

Check the recording signed out before sharing. Confirm the webcam and microphone are present and both passages are legible.
