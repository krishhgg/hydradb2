# Decisions

December 12, 2026, 12:36 AM PST. Build a demo and drafts in a private repository. Use GPT-6.3 Astra low for workers and answer generation, medium for lead review. Use only that model for reviews. Limit inference to $25. No hosting purchase, publication or submission. Merge after CI and review.

12:37 AM. Both reviews confirmed access to the official NDA split. Use deterministic SelfGraph extraction to preserve the inference budget. Test retrieval on development documents before spending on test answers. SelfGraph's December local HydraDB support allows a single-command startup. Pin the SDK revision because the released Python package lacks this startup path.

12:41 AM. Local Docker ran HydraDB 0.5.0. The hosted runner refused to start due to account billing. Keep PRs open and run the same tests locally. All arms return three spans. Run both readers independently and charge failures against the local budget. No test selection by outcome.

12:47 AM. All 2,091 official pairs completed. We then added an exploratory ablation for the 253 prompts changed by parent traversal. Equivalent prompts use the original graph receipt. Traversal lost six correct labels overall, so we cannot attribute the accuracy gain to that step. We kept it because correct answers with every gold citation rose by 43. This follow-up metric permits extra citations. See results/summary.json.

12:48 AM. Replay reproduced the summary byte for byte. The local review desk passed the desktop and phone interaction checks. External publication remains pending.

## December 12, full restart

12:55 AM PST. Preserve the first version in docs/first-pass and on review-desk. Keep GPT-6.3 Astra medium as lead and low for independent workers, research, reader and review. The entrant confirmed pre-event work is allowed and requested Astra-only review as an explicit Greptile exception. Maintain the $25 cumulative budget, private visibility and CI plus review merge gate. Full process overrides compression. The original spend estimate is $8.72.

12:58 AM PST. Gate 1. The announcement and Luma agree on sponsor and benchmark. The published tests differ in whether they supply the answer documents. Compare both the professional workflow and the fairness of a retrieval experiment before choosing. See brief.md for unknowns.

12:59 AM PST. Gate 2. Retain five different decisions for review. The two new archive options have accessible official human tests, but differ in corpus construction. FinQA and QASPER have confounding arithmetic and free-form scoring. Require a falsifiable control for all five.

1:00 AM PST. Gate 3. Independent attacker D/B/C/E/A and defender B/D/E/A/C maintained their rankings after exchange. Both require testing dates and period-aware shortcuts. Wrote both screening contracts before implementation. No test tuning or paid inference at this gate.

1:05 AM PST. Date desk failed. On the corrected run nearest year found seven more target strings than graph retrieval. No paid answer run. Reviewer also caught a finance header scoring error. All methods now receive credit for a header when any row containing it is retrieved. Added regression tests and started fresh traversal. The new commercial case for C justifies a conditional fallback, with a frozen disjoint development and distractor protocol.

1:07 AM PST. Gate 4. Filing traversal failed even with the corrected header. Opened the preregistered quiz fallback. With similar-title distractors it recovered both sources on 86.39% of 338 development questions versus 49.41% for a second dense search and 36.39% for BGE. Paired lower bound over second search was 25.35 points, resampling 105 source pairs. Clean archive lift was positive. Shuffling reduced retrieval to 15.09%. The next gate is reader accuracy on the unmodified test questions with custom retrieval.

1:10 AM PST. The verified archive has 1,160 records. The graph retrieved 73.79% of both-title pairs and a second dense search 49.82%. Extending BGE over all long windows moved its 467 hits to 469 of 1,118. Before seeing answer scores, add the frozen title-only ranking as a secondary reader ablation. It needs only 176 new requests after exact-prompt sharing, with estimated upper reservation $1.40. Confirmed sample is for checking support of graph answers only. No human workflow impact claim.

1:12 AM PST. Verified gate passed. Sourcepair improved exact match by 22.00 points over BGE and joint answer plus title recovery by 16.73 points over second search. The latter interval is 10.90 to 22.50 points. The title-only reader scored 31.04%. Twelve tests passed. A complete cached replay regenerated the score file byte for byte. Sourcepair is the technical choice. The corpus is unusually rich in answer-related links. No commercial validation follows from these results.

1:13 AM PST. Gates 5 and 6. Limit the product to a second editor checking two sources and exporting a decision. A paid quiz team has repeat volume and a visible review process. It might already require writers to do the same work. Test that with an editor crossover study. No buyer contact, production hosting or public release.

1:14 AM PST. Gates 7 and 8. Three fresh readers assessed the pitch. The problem moved from 3 to 5. The method and limitation remained at 4. Clarify them in the live demonstration. Select Sourcepair under the limits in recommendation.md. Proceed to the authorized local MVP. No automatic publication.

1:22 AM PST. A clean virtual environment downloaded the public inputs, rebuilt the archive on a fresh HydraDB node and reproduced quiz.json byte for byte with make replay. make eval also passed with local receipts. The separate NASA and ESA import returned 2023, including the expected link from Webb telescope to Ariane 5. The mobile and desktop checks passed on the retained round-three design. Two later rounds failed to improve it. Review found that source changes could retain stale approvals. Each saved decision now uses a digest over the question, method, evidence, URLs and answer. Thirteen tests pass. The cumulative ledger reads $15.6793. No hosted CI success or merge claimed.
