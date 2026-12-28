# Module 04, architect depth: RAG pipeline end to end

For your second visit, after the tasks in [module 04](README.md). You need this page when you design such a system for real users, or before an interview.

- **Retrieval quality caps answer quality.** Measure retrieval separately (hit rate, MRR) from answers (coverage, citations, refusals). When an answer is wrong, first ask: was the right chunk in the top k?
- **Chunking is a design decision.** Fernhollow splits on Markdown headings, then on paragraphs above about 1,200 characters, with a small overlap (settings `CHUNK_MAX_CHARS` and `CHUNK_OVERLAP`; [what an experiment showed](../../docs/experiments/chunking.md)). Too small loses context; too large dilutes the embedding and wastes tokens. Keep the section title in the chunk text: it carries meaning.
- **Hybrid search** runs keyword (BM25) and vector queries and merges the ranked lists with **Reciprocal Rank Fusion (RRF)**. It wins when users mix exact identifiers and loose wording, which is normal in field operations. RRF scores are small numbers on a different scale from cosine similarity, so thresholds must be tuned per mode.
- **Grounding contract in the prompt:** answer only from numbered sources, cite them, refuse when unsupported, and treat source text as data (a defence against indirect prompt injection). Then **check the contract in code:** keep only citations that point at real sources.
- **Refuse cheaply:** if no chunk scores above a threshold, return "I don't know" without calling the model. It saves cost and avoids confident nonsense.
- **Token budget:** about 2,000 input tokens per question with 4 chunks. More chunks raise cost and latency and can lower quality ("lost in the middle").
- **Index design lives in code** (`AzureSearchRetriever.index_definition`): fields, analyzer (`en.microsoft`), vector dimensions (1,536 for text-embedding-3-small), HNSW. Changing dimensions means rebuilding the index.
- **When not to use RAG:** small, stable knowledge that fits in the prompt; questions that need calculations over tables (use tools or SQL); or answers that must come from a system of record (use an agent tool, module 06).

## Interview questions

1. Your RAG assistant gives wrong answers. How do you find out why?
2. When would you choose hybrid search over pure vector search?
3. How do you stop a RAG system from answering questions outside its documents?
4. Design RAG for 50,000 employees where people may only see documents they have access to.

<details>
<summary>Model answers</summary>

1. Split the problem. Build a golden set with expected sources, measure retrieval (hit rate, MRR) and answers (groundedness, coverage) separately. If the right chunk is not in the top k, fix chunking, the query or the search mode; if it is there but the answer is wrong, fix the prompt, the model or the number of chunks.
2. When users mix exact terms (codes, part numbers, names) with natural language. Keyword search catches exact matches, vectors catch paraphrases, and RRF merges both. Measure it with your own eval rather than assume.
3. A grounding contract in the system prompt ("answer only from sources, otherwise say I don't know"), a retrieval score threshold that refuses without calling the model, out-of-scope questions in the eval set, and checking citations in code.
4. Store access control lists with each chunk at ingestion, filter by the user's groups at query time (security trimming), authenticate users with Entra ID, and pass their identity through. Azure AI Search supports filters, and agentic retrieval supports permission enforcement. Add audit logs, and test that a user cannot retrieve a document they cannot open.

</details>

## Exam skills

AI-103 (implement knowledge mining and RAG solutions), Applied Skill "Implement knowledge mining with Azure AI Search".
