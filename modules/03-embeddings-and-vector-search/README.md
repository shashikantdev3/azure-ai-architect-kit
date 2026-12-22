# Module 03: Embeddings and vector search

**You will build:** vector, keyword (BM25) and hybrid (RRF) search by hand, a comparison of all three on the golden set, and a sizing estimate for a vector index, so you can explain what Azure AI Search does for you and what it costs.
**Time:** about 4 hours. **Cost:** Local for most tasks; Free tier for the Azure task. **Week:** 2.
**Certifications:** AI-103 (implement knowledge mining and RAG solutions), Applied Skill "Implement knowledge mining with Azure AI Search".

## The idea in plain English

An **embedding** turns a piece of text into a long list of numbers, such as 1,536 of them. Texts with similar meaning get lists that point in a similar direction. "Lock the rotor" and "insert the locking pin" end up close together even though they share few words. **Cosine similarity** measures how close two lists point: 1 is the same direction, 0 is unrelated.

**Vector search** embeds the question and finds the chunks whose embeddings are closest. It is good at meaning and paraphrase, and weak at exact codes: to an embedding model, `Y-310` and `Y-410` can look almost the same.

**Keyword search** (BM25) counts matching words, gives rare words more weight, and gives short chunks a small advantage. It is very good at codes, part numbers and names, and it misses synonyms.

**Hybrid search** runs both and merges the two ranked lists with **Reciprocal Rank Fusion (RRF)**: a chunk ranked high in either list rises, and a chunk ranked high in both rises most. Field technicians mix codes and loose wording, so Fernhollow uses hybrid by default.

Comparing every vector with every other is exact but slow at scale. Real vector databases use an **approximate** index (HNSW) that is far faster and finds almost all of the true nearest neighbours.

## Architect depth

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

## What changes in Fernhollow Assist

Nothing in the app. You rebuild its retrieval by hand to understand it, and measure it.

```mermaid
flowchart LR
    q([question]) --> emb[embed question<br/>same model as the index]
    q --> tok[tokenize]
    emb --> vec[vector search<br/>cosine, top k]
    tok --> kw[keyword search<br/>BM25, top k]
    vec --> rrf[RRF merge<br/>1 / 60 + rank]
    kw --> rrf
    rrf --> top[top 4 chunks to the prompt]
    subgraph index[index]
        chunks[(47 chunks<br/>text + vector)]
    end
    chunks --> vec
    chunks --> kw
```

## Tasks

To restrict an API answer to one document, pass its `doc_id` in the request. The ID
is derived from the Markdown filename: lowercase, without `.md`, with non-alphanumeric
characters replaced by hyphens. For example, with the local app running:

```bash
curl -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" -d '{"question":"What is the climbing wind speed limit?","doc_id":"climbing-and-weather-limits"}'
```

Omit `doc_id` to search all documents. This optional user-supplied filter is **not**
an authorization or document-access control.

### Task 03.1: See embeddings work (and fail)

**Cost:** Local | **Time:** 30 min

1. Run `python modules/03-embeddings-and-vector-search/starter/try_search.py similar --mode stub`. It embeds five sentences and prints a cosine similarity table.
2. If you have Docker running (`docker compose up -d`), run it again with `--mode local`.
3. Compare sentence 0 ("lock the rotor") with sentence 1 ("insert the locking pin") in both tables.

**Check it worked:** you can explain why the stub scores them low (it hashes words, so `lock` and `locking` are different words) and whether the local model scores them higher (it should, because it learned meaning), and why the canteen sentence is far from everything.

### Task 03.2: Build the three searches yourself

**Cost:** Local | **Time:** 60 min

1. Open `modules/03-embeddings-and-vector-search/starter/vector_search_starter.py`. Implement `cosine`, `normalize`, `exact_top_k`, `bm25_scores`, `rank`, `rrf`, `recall_at_k` and `vector_index_bytes`.
2. Run `pytest modules/03-embeddings-and-vector-search/starter -q` until it passes. The reference answer is `solution.py`; try first.

**Check it worked:** all starter tests pass, and you can say in one sentence each what BM25's `k1` and `b` do and why RRF uses ranks instead of scores.

### Task 03.3: One question, three rankings

**Cost:** Local | **Time:** 20 min

1. Run `python modules/03-embeddings-and-vector-search/starter/try_search.py search --question "What does fault code Y-310 mean?"`.
2. Look at where the chunk "Y-310 Yaw motor overcurrent" sits in the vector, keyword and hybrid lists.
3. Try a paraphrase with no code in it, for example `--question "the motor that turns the nacelle is drawing too much power"`.

**Check it worked:** you can point at one question where keyword search wins and one where it loses, and say what hybrid did in each case.

### Task 03.4: All three on the golden set

**Cost:** Local | **Time:** 30 min

1. Run `python modules/03-embeddings-and-vector-search/starter/try_search.py compare --mode stub`.
2. If you have Docker: run it with `--mode local`.
3. Read the question ids listed under "keyword beats vector" in `eval/golden.jsonl`, and work out why.

**Check it worked:** you have a small table (mode, hit rate, MRR) for each embedding model you tried, and one sentence on why the stub's numbers do not predict a real model's. In module 04 (Task 04.5) you measure the same thing inside Azure AI Search.

### Task 03.5: Size a vector index

**Cost:** Local | **Time:** 30 min

Use `vector_index_bytes` from your starter.

1. Fernhollow today: 47 chunks, 1,536 float32 dimensions, 1% overhead.
2. A fleet-wide version: 2,000,000 chunks, at 1,536, 1,024 and 512 dimensions, each in float32, float16 (2 bytes) and int8 (1 byte).
3. Find the vector index quota per partition for the Basic and Standard tiers on [Service limits](https://learn.microsoft.com/azure/search/search-limits-quotas-capacity), and work out how many partitions each option needs.

**Check it worked:** you have a nine-row table (dimensions x type, size in GB, partitions on Basic and on S1) and a one-line recommendation that says what you would need to measure before choosing a compressed option.

### Task 03.6: Look at scores and filters in Azure

**Cost:** Free tier | **Time:** 30 min

Needs the `free` or `payg` profile from module 00, with the index built.

1. In the Azure portal, open your search service, then Search explorer on `fernhollow-docs`, and switch to the JSON view.
2. Run `{"search": "rotor lock", "count": true, "select": "doc_id,section"}` and note `@search.score` for the top results.
3. Add `"filter": "doc_id eq 'lockout-tagout'"` and run it again.
4. Open the Usage tab on the service overview and find the vector index size.

**Check it worked:** you can explain why these BM25 scores look nothing like cosine similarity or RRF scores, what the filter changed, and how much vector storage the 47 chunks use.

### Task 03.7: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: what an embedding is, why keyword search still matters, how RRF merges two lists, why HNSW is approximate, and what happens if you change the embedding model.

**Check it worked:** all five points in about a minute, without notes.

## Common mistakes

- **Mixing embedding models** between indexing and querying, or after an upgrade. Search silently returns poor results.
- **`EMBEDDING_DIMENSIONS` not matching the model or the index.** Indexing fails, or you must rebuild.
- **Using one score threshold for every mode.** Cosine, BM25 and RRF scores are on different scales.
- **Vector-only search for codes, part numbers and names.** Use hybrid.
- **Comparing stores or settings by feel.** Run the golden set before and after.
- **Turning on compression without measuring recall.** Compare against an exhaustive query on the same index.
- **Forgetting that HNSW lives in memory.** Vector quota, not document count, often decides the tier and partitions.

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

## Clean up

Nothing to tear down for local tasks. For Task 03.6, if you deployed only for this module: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). Module 04 puts retrieval and generation together into the full RAG pipeline and measures it in Azure AI Search.
