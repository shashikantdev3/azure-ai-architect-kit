# Module 03 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C03.1: Cosmos DB vector search, compared with AI Search

**Cost:** Free tier | **Difficulty:** Advanced | **Level:** Senior

Add a `CosmosRetriever` that stores Fernhollow's chunks and vectors in Azure Cosmos DB for NoSQL with vector search, behind the same `Retriever` interface, using Entra ID (no keys). Run the golden set against it and against Azure AI Search.

**Done when:** `SEARCH_PROVIDER=cosmos` works with unit tests on a fake transport; the Bicep (or a documented bring-your-own setup) uses the Cosmos DB free tier and managed identity; both result files are in `eval/results/`; an ADR compares the two stores on quality, hybrid and filter features, security model, cost at 50,000 and 2,000,000 chunks, and operations, and recommends one for Fernhollow.

**Hints:** start from `QdrantRetriever` in `src/fernhollow/retrieval.py`. Read the current Cosmos DB vector search docs on Learn and record the page dates in [research-notes.md](../../docs/research-notes.md).

### C03.2: Shorter vectors, measured

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

text-embedding-3 models can return fewer dimensions. Rebuild the `payg` index at 1,536, 1,024 and 512 dimensions and measure what you lose and save.

**Done when:** a result file per setting is in `eval/results/`; a short report has a table of dimensions vs hit rate, MRR and vector index size (from the portal Usage tab or the index stats API); the report recommends a setting and says what would change the recommendation. Cost: under 1 USD.

**Hints:** `EMBEDDING_DIMENSIONS` already flows to the embedding call and the index definition; you must delete the index (or use a new `AZURE_SEARCH_INDEX` name) before re-ingesting.

### C03.3: Vector compression and HNSW recall

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Add optional scalar quantisation with rescoring to the index definition (a setting such as `SEARCH_VECTOR_COMPRESSION=none|scalar`), and write a script that measures HNSW recall against an exhaustive query on the same index.

**Done when:** unit tests cover both index definitions and the exhaustive query body; `scripts/vector_recall.py` reports recall@4 and recall@10 for all golden questions using `recall_at_k` from the module 03 solution; a report compares `none` and `scalar` on recall, hit rate, MRR and vector index size, with page dates for every Learn fact used; you ran it on `payg` and tore it down.

**Hints:** `"exhaustive": true` on a vector query gives the exact neighbours; [Compression and storage](https://learn.microsoft.com/azure/search/vector-search-how-to-configure-compression-storage) shows the index settings. You will need a newer `AZURE_SEARCH_API_VERSION` (see C03.6).

### C03.4: Embedding model standard and re-index runbook

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Every team that builds search will one day change its embedding model. Write the standard and the runbook all teams follow: `docs/standards/embeddings.md`.

**Done when:**

- The standard covers approved embedding models and dimensions, recording the model and version with every index, evaluation before a change, the blue and green index cutover (build a new index, compare, switch by configuration, keep the old one for rollback, then delete), cost of re-embedding, and who signs off.
- A CI check (`scripts/check_embedding_config.py`, with unit tests) fails when the configured dimensions do not match the model in the infrastructure parameters.
- An ADR explains what is central and what each team decides.
- The runbook has a worked example: moving Fernhollow from `text-embedding-3-small` to `text-embedding-3-large`, with time and cost estimates and their sources.

### C03.5: Metadata filters in every retriever

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add an optional filter (for example `doc_id` or a new `category` field) to the `Retriever` interface, implemented for the in-memory store, Qdrant and Azure AI Search, and expose it on `/api/chat`.

**Done when:** unit tests prove each retriever returns only matching chunks; the Azure request uses a pre-filter (`vectorFilterMode: preFilter`) and the filter syntax is escaped safely; the stub eval gate still passes; the README of module 03 or 04 shows one example call.

**Hints:** a filter is how security trimming (C04.7) works; design the interface with that in mind.

### C03.6: Upgrade the Search REST API version

**Cost:** Free tier | **Difficulty:** Intermediate | **Level:** Architect

Fernhollow calls Azure AI Search with `2024-07-01`. Move the default to the latest stable version named on Learn, and prove nothing broke.

**Done when:** the default in `config.py`, `.env.example` and the docs is updated with the Learn page and its date in [research-notes.md](../../docs/research-notes.md); unit tests still pass; you ran ingestion and the eval on `free` or `payg` with the new version and committed the result file; the PR lists any request or response field that changed.
