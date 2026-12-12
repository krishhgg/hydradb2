# NDA evidence experiment

On the first ten official development NDAs, compare BGE small cosine retrieval of three source spans with the same retriever following legal topic links in HydraDB. Require a gain of five percentage points in mean fraction of gold spans found across questions with evidence. Check a neighboring span control. Stop if graph ingestion or retrieval fails, or no gain appears after one hour. The pilot measures retrieval only. Test answer accuracy separately on untouched test documents with the same model and prompt. Report any subset explicitly.
Each method gets three spans per question. The neighbor control takes the best vector hit and its immediate neighbors, filling gaps by vector rank.
