# Module 05: Advanced RAG and retrieval evaluation

**You will build:** retrieval metrics beyond hit rate (precision, recall, nDCG), a failure analysis that puts every golden question in a bucket, a compare script that works as a release gate, and an evidence-based view of when semantic ranking and agentic retrieval are worth their cost.
**Time:** about 5 hours. **Cost:** Local for most tasks; Free tier or Pay-as-you-go for the semantic ranker test (cents). **Week:** 4.
**Certifications:** AI-103 (implement knowledge mining and RAG solutions), Applied Skill "Implement knowledge mining with Azure AI Search".

## The idea in plain English

In module 04 you built a RAG pipeline and measured it with one number for retrieval: hit rate, "did the right document show up at all". Advanced RAG is mostly about **knowing why it fails** and fixing the right thing.

Think of a librarian fetching books for a question. You can grade them on:

- **Precision:** of the books brought, how many were useful?
- **Recall:** of the useful books, how many were brought?
- **nDCG:** were the most useful books on top of the pile?

When an answer is wrong, the cause is in one of a few places: the right text was never found, it was found but ranked low, it was found but the model ignored it, or the model answered when it should have said "I don't know". Each cause has a different fix, so you sort failures into buckets before you change anything.

Then come the bigger tools:

- **Semantic ranker:** a second, smarter librarian who re-reads the top 50 results and reorders them by meaning.
- **Query rewriting:** asking the question several ways.
- **Agentic retrieval:** a model breaks a complicated question into smaller searches, runs them in parallel and merges the results.

Each one adds cost and latency, so you only keep what the numbers justify.

## Architect depth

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
- **Choose per question type, not per fashion.** Single facts and codes: hybrid, maybe plus semantic. Multi-part and conversational questions: agentic retrieval, if the latency budget allows. Build the golden set with these types tagged, and decide with per-type numbers (challenges C05.1 and C05.5).
- **Chunking is still the biggest lever.** Keep titles and section names in chunks, do not split procedures in the middle, and re-run the eval after every change (C04.3).
- **A comparison is a release gate.** Any change to chunking, retrieval, prompt or model needs a before and after on the same golden set and profile, with an agreed tolerance. Latency is noisy, so give it a wider, relative margin.

## What changes in Fernhollow Assist

Nothing in the default app. You add analysis tools in the module folder, and challenges move the useful parts into `src/fernhollow`.

```mermaid
flowchart LR
    q([question]) --> plan{simple or complex?}
    plan -->|code, single fact| hybrid[hybrid search<br/>BM25 + vector, RRF]
    plan -->|multi-part, follow-up| agentic[agentic retrieval<br/>planned subqueries]
    hybrid --> sem[semantic ranker<br/>top 50, score 0 to 4]
    agentic --> sem
    sem --> gate{score above<br/>threshold?}
    gate -->|no| idk[I don't know]
    gate -->|yes| llm[answer with citations]
    llm --> eval[(eval results)]
    eval --> analyse[analyse_results.py<br/>metrics + failure buckets]
    analyse --> compare[compare before / after<br/>release gate]
```

## Tasks

### Task 05.1: Metrics beyond hit rate

**Cost:** Local | **Time:** 60 min

1. Open `modules/05-advanced-rag/starter/retrieval_quality_starter.py`. Implement `precision_at_k`, `recall_at_k`, `ndcg_at_k`, `failure_bucket` and `regressions`.
2. Run `pytest modules/05-advanced-rag/starter -q` until it passes. The reference answer is `solution.py`; try first.

**Check it worked:** all starter tests pass, and you can explain why document-level precision@4 cannot go above 0.25 when one document is expected.

### Task 05.2: Put every failure in a bucket

**Cost:** Local | **Time:** 30 min

1. Run `python modules/05-advanced-rag/starter/analyse_results.py analyse eval/results/stub.json`.
2. For each question outside the `ok` bucket, open it in `eval/golden.jsonl` and the matching item in the result file. Write one line on the cause.
3. If you ran the Local profile in module 01 or 04, analyse that result file too and compare the buckets.

**Check it worked:** you have a table (question, bucket, cause, likely fix), and you can say which bucket you would fix first and why.

### Task 05.3: Sweep the retrieval threshold

**Cost:** Local | **Time:** 30 min

1. Run the stub eval three times with different thresholds, for example in PowerShell:

   ```powershell
   $env:MIN_RETRIEVAL_SCORE="0.0";  python scripts/run_eval.py --profile stub --label s00
   $env:MIN_RETRIEVAL_SCORE="0.2";  python scripts/run_eval.py --profile stub --label s20
   $env:MIN_RETRIEVAL_SCORE="0.35"; python scripts/run_eval.py --profile stub --label s35
   ```

   In bash, put the variable in front: `MIN_RETRIEVAL_SCORE=0.35 python scripts/run_eval.py ...`.
2. Analyse each file and compare `s20` with `s35` using `analyse_results.py compare`.
3. Remove the variable afterwards (`Remove-Item Env:MIN_RETRIEVAL_SCORE`) and delete the three result files.

**Check it worked:** you can show which questions moved into `retrieval_miss` as the threshold rose, whether the missed refusal was fixed, and the exit code of `compare` (1 means the gate failed).

### Task 05.4: Write the questions your users will really ask

**Cost:** Local | **Time:** 30 min

1. Copy `eval/golden.jsonl` to `eval/hard.jsonl` (do not commit it unless you do challenge C05.5).
2. Add five questions in the same format, using only facts from `data/docs`: one with a typo in a key word, one that asks two things at once, one follow-up that only makes sense after another question ("and what about the brakes?"), one that uses a word the documents do not use, and one about a turbine model Fernhollow does not have (`"category": "out_of_scope"`, `"expected_docs": []`).
3. Run `python scripts/run_eval.py --profile stub --label hard --golden eval/hard.jsonl`, then analyse the result with `--golden eval/hard.jsonl`.

**Check it worked:** you know which of your five questions fail and in which bucket, and which of them agentic retrieval is designed for.

### Task 05.5: Semantic ranker in Azure

**Cost:** Free tier + Pay-as-you-go | **Time:** 40 min

Needs the `free` or `payg` profile from module 00, with the index built. The first 1,000 semantic queries a month are free.

1. In the Azure portal, open your search service, then Indexes, `fernhollow-docs`, Semantic configurations. Add one: title field `title`, content field `text`, keyword field `section`.
2. In Search explorer (JSON view), run a query with and without semantic ranking, for example `{"search": "what stops the rotor turning while I work inside", "select": "doc_id,section", "top": 5}`, then the same with `"queryType": "semantic", "semanticConfiguration": "<your name>"`.
3. Compare the order and the `@search.rerankerScore` values for three questions, including one fault code.
4. Record whether the semantic query worked on your tier. If it fails on Free, record the error message.

**Check it worked:** you have the before and after order for three questions and one line: "semantic ranker works / does not work on the Free tier (date)". Open a pull request that adds that line to [the verification log](../../docs/maintainers/verification-log.md).

### Task 05.6: Classic or agentic? Decide per question type

**Cost:** Local | **Time:** 30 min

1. Read [Agentic retrieval](https://learn.microsoft.com/azure/search/agentic-retrieval-overview) and note what it costs and what it adds.
2. Fill in a table for four Fernhollow question types (fault code, single procedure fact, two-part question, follow-up in a conversation): the retrieval you would use, the expected latency impact, the cost drivers, and the evidence you would need.
3. Write it as a short ADR draft with a "how we will measure" section.

**Check it worked:** the ADR makes a different choice for at least two question types and names the metric and threshold that would change your mind.

### Task 05.7: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: precision versus recall versus nDCG, the failure buckets and their fixes, what the semantic ranker can and cannot do, and when agentic retrieval is worth its latency.

**Check it worked:** all four points in about a minute, without notes.

## Common mistakes

- **Tuning the prompt when retrieval is the problem.** Bucket first.
- **One metric for everything.** Hit rate can stay flat while ranking gets worse; watch nDCG and MRR.
- **Expecting the semantic ranker to find missing documents.** It only reorders the top 50.
- **Thresholds copied between search modes or embedding models.** Re-tune them every time.
- **A golden set of easy questions only.** Add typos, multi-part questions, follow-ups and out-of-scope traps, tagged by type.
- **Turning on agentic retrieval everywhere** without a latency budget or a per-type comparison.
- **Calling a run better because of one good answer.** Compare whole runs with a tolerance.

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

## Clean up

Delete the result files you made for experiments, unless a challenge asks you to commit them. If you deployed only for Task 05.5: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). Module 06 gives the assistant tools: a technician agent that can look things up and create work orders.
