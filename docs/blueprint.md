# Sourcepair build contract

A quiz editor can check the proposed answer to a multistep clue against two linked records, inspect the phrase connecting them and send a decision with sources to a second reviewer.

## What earns a place in the first build

| Editor's need | Behavior | Component | Acceptance |
|---|---|---|---|
| Check a question without knowing the answer | Rank a title and follow a mention to the next record. Exclude proposed answer, labels and question decomposition | archive, mentions, pairs | Reordering input articles leaves hits unchanged. Removing links can change the second hit |
| See what changed | Compare the two-source graph path, vector hits and a second search against one another | review desk | Both source titles, reader excerpts and exact matched phrase stay visible. Reversed mentions retain their actual direction |
| Challenge an answer | Show the short answer, distinguish an abstention, incomplete generation or missing edge, flag uncertainty | reader, review desk | No automatic approval. A title link proves only that a text mentions another title. A missing hit never becomes a fact |
| Hand off a decision | Editor selects verified, rewrite or alternate answer and exports notes and sources | local export | No answer key appears in a new clue. Source links and original passage numbers survive export |
| Bring an archive | Accept a local JSON array of title, text and source URL, plus a draft question | local review command | Unseen public example works offline after model installation. Inference is opt-in for imported content |
| Inspect cost and evidence | Read paired outcomes and timings from recorded receipts | reader, checks, replay | Recomputed scores fail on an absent receipt or a changed prompt |

## Data and operations

Each distinct source text and title becomes a page node. A mention records source, destination and offsets into the original text. The SDK extracts the links and materializes a two-hop neighborhood in HydraDB. The graph ranker uses these stored links in either direction. The sentence containing the mention may be outside the reader's truncated excerpt, so the interface must distinguish full source and excerpt. Both documents can rely on the same underlying author. A link is not independent confirmation.

Start with a private, offline review desk for the measured archive. Verify import on separate, sourced material. Then run blind pitch and UI comparisons before finalizing the recording script. No deployment or publication without approval. A paid pilot needs rights-cleared references, a CMS import, retention controls and blinded reviewer timing. Defer production authentication, shared queues, automated approvals and broad web search.
