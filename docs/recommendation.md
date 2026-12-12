# Build Sourcepair for quiz editors

An editor checking a clue about a director's mother needs the film credit and the biography. Sourcepair follows the name in the first record to retrieve the second. It shows both excerpts so the editor can check the reasoning and hand off a decision.

| Candidate | Decision |
|---|---|
| Sourcepair | Advance. It passed the preregistered retrieval and answer tests with hard distractors. A publisher's verification desk is a better fit for wordplay and arithmetic than general news. |
| Date desk | A nearest-year rule recovered seven more targets on the pilot. |
| Filing reconciliation | The graph lost 21 complete operand sets against header-aware vector retrieval. |
| Proviso | Preserve as a working alternative. Removing structural links improved answer accuracy. |
| Research methods | Figures and long-form scoring complicate attribution. No implementation test. |

## Evidence

[Measured results](../results/quiz.json) come from the 1,118 verified MoreHopQA questions. The original benchmark gives the reader two relevant documents. Our experiment instead pools them, deduplicates them and adds similar-title distractors. This is a custom retrieval task. The reader scored 57.07% with graph links, 35.06% with vector retrieval, 40.97% with two dense searches and 31.04% with title boosts alone. At the same two-source limit, the graph corrected 299 vector mistakes and introduced 53. Replaying recorded responses reproduced the summary exactly.

Recovering both titles and the expected answer improved 16.73 points over the second search. The paired interval was 10.90 to 22.50 points. A flat mention index can implement the same links. The result attributes the gain to traversing mentions. It does not establish superiority of the database engine. The corpus favors connected pairs, and shared source titles reduce independence. No approval should be automated on these results.

## Delivery order

1. Preserve the frozen tests and artifacts. Rebuild graph and reader inputs before replay.
2. Implement the [review workflow](blueprint.md) with local decision export and a separate import command. Verify it with independent material.
3. Show the film clue and a failure side by side with source text. Run a cold read on desktop and phone. Keep only changes that improve comprehension without breaking comparisons.
4. Prepare [the recording and submission](pitch.md). Keep the repo private until released by the entrant. Confirm final form and deadline on Discord before December 14, 7:30 PM PST.

[Commercial plan](opportunity.md) targets a managing editor. A timed study with real manuscripts is the next test. No editor interviews, paid pilot or time savings have been established.
