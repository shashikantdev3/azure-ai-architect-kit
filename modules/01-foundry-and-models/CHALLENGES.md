# Module 01 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C01.1: Model comparison harness

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Add `scripts/compare_models.py`: given a list of deployments (or local model names), it runs the golden set on each, writes one result file per candidate, and prints the comparison table from Task 01.5. It must also work with `--profile local` so people without Azure can use it.

**Done when:** one command produces result files and the table for at least two candidates; unit tests cover the parts that need no network; you commit a result table for gpt-5.4-mini, gpt-5.4-nano and one local model, with a short recommendation in the PR.

**Hints:** reuse `fernhollow.evaluation.run` and the functions from the module 01 starter; set `AZURE_AI_CHAT_DEPLOYMENT` or `LOCAL_CHAT_MODEL` per candidate.

### C01.2: Capacity and cost plan for 2,000 technicians

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Write `docs/experiments/capacity-plan.md`: a cost and quota plan for 2,000 technicians at 10 questions a working day, growing to 10,000 users in a year. Use measured tokens per question (from an eval result file, yours or one in the repo), current prices from the [Azure Retail Prices API](https://prices.azure.com/api/retail/prices), and the quota rules on [Learn](https://learn.microsoft.com/azure/foundry/openai/quotas-limits).

**Done when:** the plan shows monthly token cost and peak TPM for both user counts; compares Global Standard pay-as-you-go with Provisioned (state the PTU price and source you used, or say it could not be confirmed) and with Global Batch for offline work; names the break-even point; lists the three assumptions that move the result most; and every price has a source and date.

### C01.3: Model lifecycle standard for every team

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Many teams will build on Foundry. Write the standard they must follow so a model retirement is never a surprise: `docs/standards/model-lifecycle.md`. Then make it enforceable: a small `models.json` inventory (deployment, model, version, owner, retirement date, replacement candidate) and `scripts/check_model_lifecycle.py`, which fails when a model retires within 120 days and no replacement has passed the eval.

**Done when:** the standard covers approved models, version pinning, the eval gate before any model or version change, ownership, the retirement runbook and an exception process; the script has unit tests and runs in CI; an ADR explains why the standard is centralised and what teams may still choose themselves; retirement dates in `models.json` link to the Learn retirement schedule.

### C01.4: Fallback model when quota runs out

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

When the main deployment returns 429 (rate limited), answer with a secondary deployment (for example gpt-5.4-nano) instead of failing, and tell the caller which model answered.

**Done when:** a setting names the fallback deployment; unit tests with a fake transport prove the fallback happens on 429 and not on 400; the response and telemetry record the model used; you ran the eval on the fallback model and the PR states the quality you give up during fallback; the threat model and an ADR explain the trade-off.

**Hints:** combine with C04.5 (retries) if it is merged. Decide which comes first: retry, or fall back.

### C01.5: Responses API client

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Foundry's newer Responses API (`/openai/v1/responses`) is the base for agents in later modules. Add it as an option next to Chat Completions, behind a setting such as `CHAT_API=responses`, using plain REST like the existing client.

**Done when:** unit tests with a fake transport cover the request body and parsing (text and usage); the eval runs on `payg` with both APIs and the PR shows both result summaries; [ADR 0003](../../docs/architecture/adr/0003-models-over-plain-rest.md) is updated with what changed and why.

**Hints:** read [Responses API](https://learn.microsoft.com/azure/foundry/openai/how-to/responses) for request and response shapes and region support, and [Reasoning models](https://learn.microsoft.com/azure/foundry/openai/how-to/reasoning) for where reasoning tokens appear in usage.
