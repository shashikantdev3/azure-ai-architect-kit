# Module 05, architect depth: Advanced RAG and retrieval evaluation

For your second visit, after the tasks in [module 05](README.md). You need this page when you design such a system for real users, or before an interview.

- **Measure retrieval and generation separately.** Retrieval: hit rate, recall@k, precision@k, MRR, nDCG. Generation: keyword coverage, citations, refusals, groundedness (module 09). A model change cannot fix a retrieval miss, and a better index cannot fix a model that ignores its sources.
- **Precision at the document level is capped** when only one document is relevant: if k is 4 and one document is expected, the best precision is 0.25. Read precision together with recall, and prefer nDCG when you care about order.
- **Failure buckets drive the fix.**

  | Bucket | Usual fix |
  |---|---|
  | `retrieval_miss` | Better chunking, hybrid search, synonyms, query rewriting, more data |
  | `ranked_low` | Semantic ranker, scoring profiles, better titles and sections in chunks |
  | `wrong_refusal` | Threshold too high, or too few chunks given to the model |
  | `facts_missing` / `not_cited` | Prompt, chunk boundaries that split the fact, model choice |
  | `missed_refusal` | Prompt rules, a retrieval score threshold, safety cases in the golden set |

- **Thresholds trade one bucket for another.** Raising `MIN_RETRIEVAL_SCORE` turns some wrong answers into refusals, and some correct answers into refusals too. Sweep it and pick the setting from the numbers (Task 05.3).
- **Semantic ranker** reranks only the top 50 results of the first query and cannot find documents that query missed. `@search.rerankerScore` runs from 0 to 4: 4 means the passage answers the question completely, 0 means irrelevant. It reads up to about 2,000 tokens per document from the fields in your semantic configuration (one title field, then content and keyword fields in priority order). It is charged per query when `queryType=semantic` and the search text is not empty: the first 1,000 queries a month are free, then about 1 USD per 1,000 ([research notes](../../docs/research-notes.md)). Sources: [Semantic ranking](https://learn.microsoft.com/azure/search/semantic-search-overview) (page dated 2026-08-05), [Configure semantic ranker](https://learn.microsoft.com/azure/search/semantic-how-to-configure) (2026-11-09).
- **Semantic ranker on the Free tier is not confirmed.** Learn's tier pages and the pricing page disagree. Task 05.5 tests it.
- **Scoring profiles** boost results by field weights, freshness, distance or tags, and work with keyword, vector and hybrid search and with semantic ranking. Use them for business rules such as "prefer the current revision of a procedure". Source: [Scoring profiles](https://learn.microsoft.com/azure/search/index-add-scoring-profiles) (page dated 2026-11-09).
- **Query rewriting** (generative, up to 10 variants) is in **public preview**, needs semantic ranking, and can drop exact identifiers such as fault codes. Keep the original query in the mix. Source: [Query rewrite](https://learn.microsoft.com/azure/search/semantic-how-to-query-rewrite) (page dated 2026-11-09).
- **Agentic retrieval** is the Foundry IQ pipeline for hard questions ([Agentic retrieval](https://learn.microsoft.com/azure/search/agentic-retrieval-overview), page dated 2026-11-23):
  - A **knowledge base** over one or more **knowledge sources** plans subqueries with a chat model, runs them in parallel, reranks each with the semantic ranker and returns merged results with references.
  - It has a generally available contract in REST API `2026-10-01`, with reasoning effort `minimal` (no planning), `low` and `medium`. Newer features are in preview versions.
  - It costs tokens twice: retrieval tokens on the search service (the first 50 million a month free, then about 0.022 USD per million) and planning tokens on your Foundry model deployment.
  - Learn says it "adds latency compared to a single-query pipeline, but it handles query complexity that a single query can't". Examples are multi-part questions, follow-ups that depend on chat history, and typos.
- **Choose by the type of question.** Single facts and codes: hybrid, maybe plus semantic. Multi-part and conversational questions: agentic retrieval, if the latency budget allows. Build the golden set with these types tagged, and decide with per-type numbers (challenges C05.1 and C05.5).
- **Chunking is still the biggest lever.** Keep titles and section names in chunks, do not split procedures in the middle, and re-run the eval after every change (C04.3).
- **A comparison is a release gate.** Any change to chunking, retrieval, prompt or model needs a before and after on the same golden set and profile, with an agreed tolerance. Latency is noisy, so give it a wider, relative margin.

## Practise

### Task 05.6: Simple search or agentic retrieval?

**Cost:** Local | **Time:** 30 min

1. Read Microsoft's page about [agentic retrieval](https://learn.microsoft.com/azure/search/agentic-retrieval-overview). What does it add, and what does it cost?
2. Take four kinds of question: a fault code, one fact from a procedure, two questions in one, and a follow-up such as "and what about the brakes?". For each one, choose the search, and say what it costs in time and money.
3. Write it down as a one-page decision. Add which number would change your mind.

**Check it worked:** you chose differently for at least two of the four, and the page names the number that you will measure.

## Interview questions

1. Your RAG assistant gives wrong answers on 15% of questions. How do you find out why?
2. What is the difference between recall@k, precision@k and nDCG, and which do you put in a release gate?
3. When would you add a semantic ranker, and how would you prove it was worth it?
4. A product owner wants "agentic retrieval" because it is new. How do you decide?

<details>
<summary>Model answers</summary>

1. Run the golden set and put each failure in a bucket: not retrieved, retrieved but ranked low, retrieved but the model ignored or refused it, or answered when it should have refused. Read the failing items, not just the averages. Then fix the biggest bucket with the matching lever (chunking or hybrid for misses, reranking for order, prompt or model for ignored sources, thresholds and safety cases for refusals) and re-run to confirm nothing else moved.
2. Recall@k: did we find the relevant documents in the top k. Precision@k: how much of the top k is relevant (it costs tokens and can distract the model). nDCG: are the relevant ones near the top. A gate usually holds recall (or hit rate) and nDCG or MRR above a floor, plus refusal accuracy, each with a tolerance, on a tagged golden set. Precision matters when context size or cost is a constraint.
3. When the right passage is usually in the top 50 but not in the top few, and questions are phrased in natural language. Prove it with the same golden set in hybrid and semantic modes: compare nDCG, MRR and hit rate per question type, add p95 latency and cost per 1,000 queries, and keep it only if the gain clears an agreed bar.
4. Tag golden questions by type, measure the current pipeline per type, and find where it fails. If multi-part and conversational questions fail and the latency budget allows, run agentic retrieval on those types and compare quality, p95 latency and cost (search tokens plus planning tokens). Route only those types to it if it wins, and record the decision and its review date in an ADR.

</details>

## Exam skills

AI-103 (implement knowledge mining and RAG solutions), Applied Skill "Implement knowledge mining with Azure AI Search".
