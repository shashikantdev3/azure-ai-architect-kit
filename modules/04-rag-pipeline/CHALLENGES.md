# Module 04 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Challenges

### C04.1: Make the golden set harder

**Cost:** Local | **Difficulty:** Starter | **Level:** Architect

Add at least 10 new questions to `eval/golden.jsonl`: paraphrases, questions that need two documents, exact codes, and tricky out-of-scope questions (for example about a turbine model Fernhollow does not use).

**Done when:** the new questions use only facts from `data/docs`; you add a before and after stub eval result; the PR names which new questions the current pipeline fails.

### C04.2: Semantic ranker, proven by eval

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Senior

Add an optional semantic ranking step (a new `SEARCH_MODE=semantic`) using the Azure AI Search semantic ranker, with a semantic configuration in the index definition.

**Done when:** unit tests cover the new request body; you deployed `payg`, ran the eval for `hybrid` and `semantic`, and committed both result files; the PR reports hit rate and MRR for both and whether semantic is worth its cost (first 1,000 queries a month free, then about 1 USD per 1,000).

**Hints:** the semantic ranker needs Basic tier or a semantic plan; check [research notes](../../docs/research-notes.md) about the Free tier.

### C04.3: Chunking experiment report

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Make chunk size and overlap configurable, run the eval for at least three settings, and write a short report.

**Done when:** `CHUNK_MAX_CHARS` and `CHUNK_OVERLAP` settings exist with tests; a report in `docs/experiments/chunking.md` has a table of settings vs hit rate, MRR and chunk count, and a recommendation.

### C04.4: Event-driven ingestion with Azure Functions

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Add a Blob Storage container for documents and an Azure Function (Flex Consumption) that re-indexes a document when it is uploaded, using an Event Grid based blob trigger and the existing `fernhollow` ingest code. See [ADR 0007](../../docs/architecture/adr/0007-ingestion-as-a-script-first.md) for why this was left out of the baseline.

**Done when:** `azd up` deploys Storage and the Function with managed identity only; uploading a changed Markdown file updates the index within a minute; deleting a file removes its chunks; ADR 0007 is updated with the new decision.

### C04.5: Retries with backoff for model calls

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add retries with exponential backoff and jitter for 429 and 5xx responses from models and Search, honouring the `Retry-After` header.

**Done when:** unit tests with a fake transport prove retries, the maximum wait, and that 400 errors are not retried; settings control the number of retries.

### C04.6: Latency budget and streaming

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Senior

Measure p50 and p95 latency for retrieval and generation separately, then add a streaming endpoint so the chat page shows the answer as it is generated.

**Done when:** a script reports p50 and p95 for 27 eval questions; `/api/chat/stream` streams tokens and the page uses it; citations still appear at the end; tests cover the non-network parts.

### C04.7: Security trimming

**Cost:** Free tier | **Difficulty:** Advanced | **Level:** Senior

Give each document an access group (for example `safety`, `commercial`) and make the API filter search results by the caller's groups.

**Done when:** the index has a filterable `groups` field set at ingestion; the search request includes a filter; tests prove a caller without `commercial` never gets warranty chunks; the threat model is updated.
