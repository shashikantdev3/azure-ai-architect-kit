# Module 03, architect depth: Embeddings and vector search

For your second visit, after the tasks in [module 03](README.md). You need this page when you design such a system for real users, or before an interview.

- **One embedding model per index.** Vector queries only make sense against vectors made by the same model: "an embedding space consisting of vectors generated from the same embedding model" ([Vector ranking](https://learn.microsoft.com/azure/search/vector-search-ranking), page dated 2026-01-21). Changing the model, its version or its dimensions means re-embedding every chunk and rebuilding the index. Plan that like a data migration (challenge C03.4).
- **Embedding models in this kit.** `text-embedding-3-small` gives 1,536 dimensions and `text-embedding-3-large` 3,072. Both accept a `dimensions` parameter to return shorter vectors, and both take up to 8,192 input tokens. One request is limited to 2,048 inputs and 300,000 tokens in total. Sources: [Foundry models](https://learn.microsoft.com/azure/ai-foundry/openai/concepts/models) (page dated 2026-09-21) and [Embeddings how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/embeddings) (2026-07-22). Locally the kit uses `nomic-embed-text` with 768 dimensions, which is why `EMBEDDING_DIMENSIONS` must match the model and the index ([profiles.md](../../docs/profiles.md)).
- **Similarity metric.** Azure AI Search supports `cosine`, `dotProduct` and `euclidean`. Use `cosine` with Azure OpenAI embeddings. For vectors already normalised to length 1, dot product gives the same order and is slightly faster. With cosine, `@search.score` is `1 / (1 + cosine distance)`, not the raw cosine, so do not compare it with numbers from another store. Sources: [Vector search overview](https://learn.microsoft.com/azure/search/vector-search-overview) (page dated 2026-08-05) and [Hybrid ranking](https://learn.microsoft.com/azure/search/hybrid-search-ranking) (2026-11-09).
- **Exhaustive KNN vs HNSW** ([Vector ranking](https://learn.microsoft.com/azure/search/vector-search-ranking)):
  - **Exhaustive KNN** scores every vector. It is exact and does not use vector index quota, but query time grows with the number of chunks.
  - **HNSW** is an approximate graph index that must sit in memory and uses vector quota. Its `m` sets links per node, and `efConstruction` (default 400, range 100 to 1,000) and `efSearch` trade build time and query time for recall.
  - You can run one query with `"exhaustive": true` on an HNSW field. That gives you the exact answer to measure HNSW recall against (challenge C03.3).
- **Hybrid merging (RRF).** Each list gives a document `1 / (k + rank)`, with k around 60. Without paging, the merge takes the top 50 keyword matches and the top k vector matches. `maxTextRecallSize` (default 1,000) controls how many keyword matches go in. RRF scores are small (at most about 1/61 per list), so a score threshold tuned for vector search is wrong for hybrid. Fernhollow's `MIN_RETRIEVAL_SCORE` must be set per mode. Source: [Hybrid ranking](https://learn.microsoft.com/azure/search/hybrid-search-ranking) (page dated 2026-11-09).
- **Size before you scale.** In-memory size of one vector field is roughly documents x dimensions x bytes per value, plus HNSW overhead (1% to 20% for float32) and room for deleted documents not yet cleaned up. 1,000 chunks of 1,536 float32 values is 6,144,000 bytes before overhead. Vector quota is per partition, so more vectors can mean more partitions and more money. On disk, vector indexes are about three times larger. Source: [Vector index size](https://learn.microsoft.com/azure/search/vector-search-index-size) (page dated 2026-11-09).
- **Compression** cuts that cost ([Compression and storage](https://learn.microsoft.com/azure/search/vector-search-how-to-configure-compression-storage), page dated 2026-11-09):
  - scalar quantisation (float32 to int8) and binary quantisation, with rescoring on the full vectors and oversampling to win back recall;
  - `truncateDimension` for text-embedding-3 models, which can be combined with quantisation;
  - narrow types such as `Edm.Half` (2 bytes);
  - `stored: false` on vectors you never return, which the page says can cut disk use by up to 50%.

  Each option trades some recall for money. Prove the trade-off with the golden set.
- **Filters.** `vectorFilterMode` decides whether a filter runs before the vector search (`preFilter`, the default for indexes created after about October 2023 and the recommended mode) or after it (`postFilter`, which can return fewer than k results). Filters are how you scope search to a site, a turbine model or a user's permissions (C04.7). Source: [Vector filters](https://learn.microsoft.com/azure/search/vector-search-filters) (page dated 2026-04-27).
- **API version.** Fernhollow's `AZURE_SEARCH_API_VERSION` defaults to `2024-07-01`. Learn now names `2026-10-01` as the latest stable version, with most compression features generally available in it. Moving up is a small, tested change (challenge C03.6).
- **Where else vectors live.** Qdrant (the kit's Local path), Cosmos DB, PostgreSQL with pgvector and others all store vectors. Choose by where the data already is, the filters and security model you need, and the hybrid and reranking features you want, not by benchmarks alone (challenge C03.1).

## Practise

### Task 03.5: How big is the index?

**Cost:** Local | **Time:** 30 min

1. In the starter file of [task 03.2](README.md#task-032-write-the-search), write `recall_at_k` and `vector_index_bytes`.
2. Work out the size for 2,000,000 chunks: with 1,536, 1,024 and 512 dimensions, each with 4, 2 and 1 byte for a number. Add 1% overhead.
3. Look up on [Service limits](https://learn.microsoft.com/azure/search/search-limits-quotas-capacity) how much vector data one partition holds in the tiers Basic and S1. How many partitions does each version need?

**Check it worked:** the largest version needs 12.41 GB and the smallest 1.03 GB. Your last sentence says what you would measure before you choose a smaller one. (How many right results get lost: `recall_at_k`.)

## Interview questions

1. Explain vector search to a business stakeholder, then to an engineer.
2. When would you choose keyword, vector or hybrid search?
3. Your vector index will grow from 50,000 to 20 million chunks. What changes?
4. The team wants to move to a newer embedding model. What is your plan?

<details>
<summary>Model answers</summary>

1. Stakeholder: we turn each passage and each question into a "meaning fingerprint" and fetch the passages whose fingerprints are closest, so people find answers even when they use different words from the manual. Engineer: we embed chunks and the query with the same model, run approximate nearest-neighbour search (HNSW) on cosine similarity, take the top k, and usually fuse with BM25 using RRF before optional semantic reranking.
2. Keyword when users search for exact identifiers, names or legal wording. Vector when they describe problems in their own words or in another phrasing. Hybrid for almost every real enterprise RAG system, because users mix both. Decide with a golden set that contains both kinds of question, and measure hit rate and MRR per mode.
3. Memory and cost: estimate vector index size (chunks x dimensions x bytes plus overhead) against per-partition quota; consider fewer dimensions, quantisation with rescoring, and `stored: false`, proving each with recall against exhaustive search. Ingestion becomes a pipeline with batching, retries and incremental updates. Filters and security trimming must be pre-filters. Latency budgets and tier choice need load tests.
4. Treat it as a data migration. Evaluate the new model on the golden set first. Build a second index with the new embeddings while the old one serves traffic, run both through the eval, switch with a configuration change, keep the old index for rollback for a set period, then delete it. Record the model version in the index metadata and in an ADR, and put the retirement date of the current model in the calendar.

</details>

## Exam skills

AI-103 (implement knowledge mining and RAG solutions), Applied Skill "Implement knowledge mining with Azure AI Search".
