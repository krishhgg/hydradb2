# Prove It, the HydraDB Hackathon

Research snapshot on December 12, 2026, 12:55 to 12:58 AM PST. This brief describes the contest only. The organizer announcement supplied by the entrant is the source for the detailed rubric. [Luma](https://luma.com/hlswhrnt) confirms SelfGraph, industry focus, public benchmark, vector baseline and schedule. The independent rules reader could not load Luma. We checked the page directly, including its event timestamps. No conflict surfaced.

## Entry and clock

The event runs December 12 at 7:30 PM to December 14 at 7:30 PM PST. No separate submission cutoff was found. Treat the end as the latest possible deadline and check Discord for changes. Luma lists Discord and a registration form. Its 61 guests at 12:56 AM PST do not indicate how many entries will compete. Solo and team entries are allowed. The entrant confirmed advance work is permitted. The build is private, solo and remote. Docker, the SDK, the database and inference work locally. Registration, remote judging and payout eligibility remain unverified. Nothing has been submitted.

## Gates and judging

| Requirement from organizer | Proof to prepare |
|---|---|
| Pick an industry and turn its documents into a graph | Show raw text entering SelfGraph, the resulting HydraDB links and an actual query |
| Every answer shows its path and sources | Let a reviewer trace a decision back to the specific records, including failures |
| Public benchmark, real documents, gold answers, official test split | Pin the source, split and scorer. Disclose any change to the retrieval setting |
| Beat vector RAG with identical text and LLM | Match prompts, passage limits, candidate corpus and model. Report accuracy, cost and latency per question |
| Reproduce with `make eval` | Demonstrate a fresh run and distinguish it from a recorded replay |

Engineering and go-to-market each count for half. Engineering asks whether a fair baseline loses, what the graph contributes and whether others can reproduce it. Commercial judging asks which professional needs the tool and why they would pay. There is one open industry challenge. The subsequent organizer announcement requires a usable deployed site, an open-source repository, a benchmark harness folder, a technical screen walkthrough with the entrant on camera and speaking in their own voice, and a separate social launch video. Gaming or overtuning leads to disqualification.

The organizer lists $500, $250 and $150, plus $50 each for a SelfGraph OSS contribution and the best X article. Submission form, specific license, video length, team cap, finalist dates, tax forms, transfer of rights and prize claim terms are unknown. Prepare a runnable project, evaluation, short recording, buyer case and article. Only the entrant can authorize publication, posting or submission.

## People and sponsor evidence

[Arinjay Wyawhare](https://luma.com/hlswhrnt) is the host. [Nishkarsh Srivastava](https://luma.com/tinyfish-duhi) is identified as founder and CEO. Neither is confirmed as a judge. No named judging panel was found on Luma, public event searches or the sponsor repositories. [Harshika Alagh's December 7 article](https://hydradb.com/blog/research-agents-knowledge-graph) argues for durable evidence across research runs. [HydraDB's EnterpriseRAG benchmark](https://github.com/hydra-db/enterpriserag-bench-hydradb) distinguishes strict and official scoring. Our inference is that an engineering judge will ask to disable edges, while a commercial judge will want a specific decision the reader can verify faster.

## Technology and competition

Dates below use Pacific time. The two sponsor repositories are general tools. No separate competition package or official scoring harness surfaced.

| Source | What shipped and what we verified |
|---|---|
| [SelfGraph 0.3.0, December 7](https://github.com/hydra-db/selfgraph/releases/tag/v0.3.0) | Entity retrieval and reranking. [Traversal code](https://github.com/hydra-db/selfgraph/blob/7c14116/src/selfgraph/retrieval.py#L2108-L2169) batches adjacency by hop, with limits and no query-specific relevance ranking. Custom text extraction and typed neighborhoods ran locally. Pin revision 7c14116 for local Docker startup. |
| [HydraDB 0.5.0, November 19](https://github.com/hydra-db/hydradb/releases/tag/v0.5.0) | Local Bolt worked with SelfGraph. Atomic relationship replacement is available. [Batch shortest paths](https://github.com/hydra-db/hydradb/blob/0deffbc/USING-HYDRADB.md#L720-L751) are documented, untested here. |
| [Graphiti](https://github.com/getzep/graphiti/blob/v0.32.1/graphiti_core/search/search_config_recipes.py) and [LightRAG](https://github.com/HKUDS/LightRAG/blob/v1.5.8/lightrag/operate.py#L7200-L7355), November releases | Hybrid BFS and distance ranking, or weighted entity and relationship retrieval, already exist. These are comparison points, not replacements for the required stack. |

November projects [Unstale](https://github.com/YashasviThakur/unstale) and [Click](https://github.com/ishaansatapathy/Click) have graph ablations. Winner status unverified. Public GitHub README searches for the Luma slug, HydraDB hackathon since December 1 and SelfGraph plus vector RAG yielded no confirmed December entry. Private and unindexed work remains unknown. No claim of novelty follows from those searches.

Local reference manifests outside the repository cover every tracked file at HydraDB 0deffbc91d262b34048e55af75ed08c80fab4449 and SelfGraph 7c14116b617cb23ce2da3312e9bbe79bc786f7ca. Manifest SHA-256 prefixes are e4631ec3d677 and 61ea17ac4941. No organizer manifest was supplied.
