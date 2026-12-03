# Module 05 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C05.1: Agentic retrieval, compared with hybrid

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Add an `AgenticRetriever` that queries a Foundry IQ knowledge base built over the `fernhollow-docs` index (REST API, Entra ID, no keys), selected with `SEARCH_MODE=agentic`. Compare it with hybrid search on a golden set that includes multi-part and follow-up questions.

**Done when:**

- Unit tests cover the request body and response mapping with a fake transport.
- The knowledge base and knowledge source are created by code or a documented script, with the API version and Learn page dates in [research-notes.md](../../docs/research-notes.md).
- Result files for `hybrid` and `agentic` (at reasoning effort `low`, and `minimal` or `medium`) are in `eval/results/`.
- A report gives hit rate, nDCG, p95 latency and cost per 1,000 questions per question type, and recommends where to use each.
- You tore the environment down.

**Hints:** start from [Agentic retrieval](https://learn.microsoft.com/azure/search/agentic-retrieval-overview). Planning tokens are billed on your model deployment and retrieval tokens on the search service.

### C05.2: Retrieval metrics in the main eval

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Move `precision_at_k`, `recall_at_k` and `ndcg_at_k` from the module 05 solution into `src/fernhollow/evaluation.py`, so every result file reports them, and add a `--min-ndcg` gate.

**Done when:** each item in the result JSON has `expected_docs`, `recall` and `ndcg`; the summary has `recall_at_k`, `precision_at_k` and `ndcg_at_k`; unit tests cover the new metrics; CI's stub eval uses the new gate with a threshold the stub passes; `eval/README.md` explains the new metrics; `eval/results/stub.json` is regenerated.

### C05.3: Query rewriting before retrieval

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Add an optional step (`QUERY_REWRITE=on`) that asks the chat model for up to three rewrites of the question, runs hybrid search for the original and each rewrite, and merges the lists with RRF. The original query must always be included, so exact codes are never lost.

**Done when:** unit tests with a fake model cover the rewrite prompt, parsing, the fallback when the reply is not usable, and the RRF merge; you ran the eval on `payg` with and without the step on a golden set that includes typos and vague wording; the PR reports quality per question type, extra tokens and p95 latency, and says whether the step should be on by default.

**Hints:** reuse `rrf` from the module 03 solution. Compare with the built-in generative query rewrite (preview) if your search tier supports it.

### C05.4: Retrieval quality standard for every team

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Teams across the organisation are building RAG assistants, each with its own idea of "good enough". Write the standard they must meet before release: `docs/standards/retrieval-evaluation.md`.

**Done when:**

- The standard covers golden set size and make-up (question types, out-of-scope and safety cases, how real questions are added safely), required metrics, minimum thresholds per risk tier, release-gate tolerances, how often to re-run, and how results are reported.
- `scripts/check_golden.py` (with unit tests) validates any golden file against the standard: unique ids, valid categories, minimum share of out-of-scope questions, and every `expected_docs` entry exists in the data folder. It runs in CI on `eval/golden.jsonl`.
- An ADR explains what is mandatory, what teams may tighten, and who approves an exception.
- The standard fits on two pages.

### C05.5: Tagged hard questions and per-type metrics

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add a `type` field to golden questions (for example `fact`, `code`, `procedure`, `multi_part`, `follow_up`, `vague`, `out_of_scope`) and report metrics per type.

**Done when:** every question in `eval/golden.jsonl` has a type; at least 12 new questions cover the harder types using only facts from `data/docs`; the eval summary includes hit rate and keyword coverage per type; unit tests cover the grouping; the stub eval gate still passes (adjust it only with a reason in the PR); a before and after stub result is committed.
