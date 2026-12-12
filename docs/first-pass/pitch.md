# Submission drafts

## One line

Proviso checks NDA claims and takes reviewers straight to the sentence that gives a clause its meaning.

## Technical answer

On all 2,091 questions in the official ContractNLI test split, Proviso answered 73.89% correctly against 60.35% for BGE vector RAG. Both used the same NDA, three spans and GPT-6.3 Astra at low effort. Estimated warm time was 1.45 versus 1.44 seconds per question. Inference cost was $0.00212 versus $0.00192 per question.

SelfGraph extracts issues, list items and their governing clauses. HydraDB stores those links and supplies the paths used to rank evidence. Most of the accuracy improvement came from the issue rules. Without the governing links, accuracy was 74.18%. A follow-up citation check showed why we kept them. Among 1,188 questions with evidence, the full graph produced 416 correct answers citing all required spans versus 373 without those links and 198 for vector search. Extra citations were allowed.

## Buyer

Procurement counsel reviewing a queue of inbound NDAs needs to verify exceptions before approving a deal. A legal operations lead could pilot Proviso against a playbook and measure review time and missed exceptions. We have benchmark evidence. We have no evidence of willingness to pay yet.

## Recording script

1. Open NDA 6 on independent development. Ask whether a vendor can develop similar material independently.
2. Click Vector RAG. It cannot establish the answer. Show what the three passages say.
3. Switch to Graph. Select span 18, then 14. The first describes independent development. The second excludes the listed items from confidential information. Highlight that the reader cited both.
4. Click Next graph miss and show how to verify a mistake. Then open Benchmark. Show accuracy, cost and latency. Explain the topic-only control and the citation result.
5. Close with the buyer and invite a legal team to test a redacted NDA. Show make replay and make eval in the README.

## X post

An NDA says "independently developed." Is that a restriction or an exception?

I built Proviso with @hydra_db and SelfGraph to follow the fragment back to the sentence that governs it.

On 2,091 ContractNLI questions it scored 73.9% vs 60.4% for vector RAG. The most useful finding was in the citations.

## X article

### What three retrieved paragraphs can leave out

I started with a vendor question. Can we develop something similar on our own? In NDA 6, the useful part of the answer starts four spans before the words "independently developed." Without the opening sentence, the list item has no clear legal effect.

Proviso asks SelfGraph to find the issue and connect the list item to the sentence that introduces it. It reads those paths from HydraDB. You can select either citation and see the surrounding agreement.

I tested the same reader on the same documents with three passages per question. Over 123 NDAs, vector search got 1,262 answers right. Proviso got 1,545 right. The improvement cost about two hundredths of a cent per question.

Then I removed the governing links. Accuracy went up by six answers. Most of the improvement over vector search came from recognizing legal topics. That left a question a reviewer would care about. Did the answer cite the whole rule?

On the 1,188 questions with supporting evidence, I counted correct answers that cited every labeled passage, allowing extra citations. Vector search gave 198. Topic matching gave 373. Restoring the links gave 416. A reviewer still needs to read the contract. Proviso makes that check possible in one view.

The next experiment is to measure how long reviewers spend verifying exceptions and what they miss. That takes real reviewers. The benchmark cannot tell me that.
