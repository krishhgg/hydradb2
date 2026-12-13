# Sourcepair recording and submission drafts

A clue about the film Brenda Brave needs two records. Vector search missed the director's biography.

Sourcepair follows a name between articles and shows the quiz editor both excerpts before a clue goes live.

## Recording plan

Generate the cards with `.venv/bin/python -m poc.frames`. The selected illustration is verified row 947, phrased more simply for narration. The desk displays the original question.

| Seconds | Show | Say |
|---|---|---|
| 0 to 12 | Film question and Vector RAG | A quiz editor needs a surname. One article names the director. The other search hit is about John Farrow. |
| 12 to 30 | Choose Sourcepair and point to Daniel Bergman | Our extractor matches article titles inside the text. SelfGraph writes those mentions into HydraDB. Our ranker follows one stored link automatically, so the editor can inspect the biography. |
| 30 to 40 | Select the link-off comparison, then return to the graph | Same reader, same two passages allowed. Without the link it misses the biography. |
| 40 to 55 | Benchmark and source recovery | We pooled the official questions' source documents and added similar names. Exact answers rose from 35.1% to 57.1%. The second vector pass scored 41.0%. The separate 55.8% figure also requires both expected titles. |
| 55 to 70 | Open a failure, flag it and export | A title match cannot verify the clue. The second editor makes the decision and keeps a source record. |

## Cold reads

Independent fresh sessions saw the four rendered cards only. Scores are qualitative simulations, not measured viewing times or feedback from event judges.

| Round | Problem, method, evidence, limits out of five | Change |
|---|---|---|
| 1 | 3, 4, 5, 3 | Clarified that Brenda Brave is a film. Named the editor and separated title recovery from verification. |
| 2 | 5, 4, 4, 4 | Clarified automatic traversal, renamed pooled retrieval and explained the second search. |
| 3 | 5, 4, 4, 4 | Stop. Narrate which code creates the edge, distinguish archive size from question count, and show the actual desk. |

## Technical answer

We evaluated every verified MoreHopQA final question under a custom pooled protocol. Our 1,160 excerpts include 559 similar-title distractors. Both methods use the same BGE index, two excerpts, GPT-6.3 Astra at low effort and normalized exact match. Sourcepair scored 57.07%, versus 35.06% for vectors, 40.97% for a second dense search and 31.04% when we removed the mention links while retaining title matching. Mean API cost was $0.00314 versus $0.00304 per question and API latency was 1.45 versus 1.43 seconds. [Scores](../results/quiz.json) and [retrieval times](../results/quiz-timing.json) are separate.

A custom SelfGraph extractor records literal mentions with source offsets. HydraDB stores the graph. We read the archive neighborhood once, then follow links in either direction at query time. A plain mention index could reproduce these connections. We do not claim exclusive database performance, original leaderboard results, independent corroboration or production accuracy.

## Buyer answer

Commercial trivia publishers already pay writers and fact-check clues. The first buyer to test is the managing editor handling recurring packs. Sourcepair returns a decision record linking the draft to the passages behind it. A blind crossover with 40 real clues would measure verification time and unsupported approvals. We have no paid commitments.

## X draft

The question asks for the surname of a film director's mother. Search finds the movie and misses the biography.

I built Sourcepair with @hydra_db and SelfGraph to follow the director's name to the second source. Across 1,118 quiz questions, accuracy went from 35.1% to 57.1%.

## Article draft

### The clue that needed a second source

Brenda Brave is a Swedish film. Its entry names Daniel Bergman as director. The question asks for his mother's surname. Search returned a second article about John Farrow.

I built Sourcepair for the editor who has to catch that mistake. SelfGraph extracts an article title where it occurs in another text and stores the link in HydraDB. Following the name brings up the biography, where the editor can read Käbi Laretei alongside Ingmar Bergman.

I used the verified MoreHopQA questions. The benchmark normally supplies both articles. I put the articles into one searchable archive and added 559 similar-title distractors. The same model got two excerpts in every run.

Vector retrieval answered 35.1% correctly. Running another dense search reached 41.0%. Following mentions reached 57.1%. When I kept title matching but removed the links, accuracy fell to 31.0%.

The graph also introduced 53 mistakes on questions vector search got right. That is why the editor can open the original excerpt, challenge a clue and send it back for a rewrite. The next test is whether an editorial team can verify real drafts faster without approving more wrong answers.
