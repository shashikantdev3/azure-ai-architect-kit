# Module 01: Foundry, models and model selection

**You will build:** a repeatable way to choose a model with numbers (quality, latency, cost per question, quota), and a written decision you can defend.
**Time:** about 4 hours. **Cost:** Local for most tasks; Pay-as-you-go for the Azure comparison (under 0.50 USD of tokens). **Week:** 1.
**Certifications:** AI-103 (choose, deploy and manage models), AZ-305 (design for cost and data residency).

## The idea in plain English

**Microsoft Foundry** is the workshop where Azure keeps its AI models. A **model** is a tool, like gpt-5.4-mini. A **deployment** is that tool checked out under a name your code uses (Fernhollow uses `chat` and `embedding`), with a speed limit (quota) and a way of paying.

Choosing a model is like hiring for a job. The smartest candidate is also the most expensive and often the slowest. You want the **cheapest model that does the job well enough**, and you can only know that by giving every candidate the same test. In this kit the test is the golden set from `eval/golden.jsonl`.

You can practise most of this module with no Azure at all: the **stub** model and a **local** model (Ollama) are two very different "candidates", and comparing them teaches the same method you will use on Azure.

## Architect depth

- **Resource model.** One Foundry resource (`Microsoft.CognitiveServices/accounts`, kind `AIServices`) holds model deployments and child **projects**. Fernhollow creates it in [infra/modules/foundry.bicep](../../infra/modules/foundry.bicep) with key-based auth turned off. Apps call the stable `/openai/v1` routes with a Microsoft Entra ID token. Source: [What is Foundry](https://learn.microsoft.com/azure/foundry/what-is-foundry).
- **Deployment type decides where data is processed and how you pay.** Source: [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types) (page dated 2026-08-06).

  | Type | Data processed in | You pay | Use it for |
  |---|---|---|---|
  | Global Standard | Any Azure region | Per token | Default; highest quota |
  | Data Zone Standard | The data zone (US, EU or APAC) | Per token | Data zone rules |
  | Standard | The chosen geography | Per token | Strict residency |
  | Global / Data Zone / Regional Provisioned | As above | Per hour for reserved PTU | Steady, high, predictable traffic |
  | Global Batch | Any Azure region | 50% discount, results within 24 hours | Large jobs that can wait (bulk evaluation, re-summarising documents) |

  Data stored at rest stays in your chosen geography for every type. The question is where **inference** runs.
- **Quota is per subscription, region, model and deployment type**, in tokens per minute (TPM). Subscriptions sit in quota tiers; Tier 0 cannot ask for increases, and a trial may have no model quota at all. Size quota against your **busiest minute**, not your daily average. Source: [Quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits).
- **Price per question = tokens x price.** A Fernhollow question sends about 2,000 input tokens (system prompt plus four chunks) and gets a few hundred back. On gpt-5.4-mini (0.75 USD in, 4.50 USD out per 1M tokens, checked 3 December 2026) that is roughly 0.002 to 0.003 USD. gpt-5.4-nano is about a quarter of that. Cached input tokens cost a tenth. Current numbers: [docs/research-notes.md](../../docs/research-notes.md).
- **Reasoning models think before they answer**, and those reasoning tokens are billed as output tokens. The `reasoning_effort` setting trades quality for cost and latency. Some reasoning models accept only the default temperature, which is why the Fernhollow client sends `temperature` only when you ask for a non-default value. Source: [Reasoning models](https://learn.microsoft.com/azure/foundry/openai/how-to/reasoning).
- **Models retire.** A model becomes "Deprecated" about 12 months after launch (new subscriptions can no longer deploy it) and retires at about 18 months. gpt-4.1-mini and gpt-4o-mini are already closed to new subscriptions, which is why this kit uses gpt-5.4-mini. Plan the next model before the date, not after. Sources: [Model lifecycle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements), [Retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule).
- **Version upgrades are a release.** Fernhollow's deployment uses `versionUpgradeOption: OnceNewDefaultVersionAvailable`, which is convenient for a course and risky for production: a new version can change answers. In production, pin the version and run the eval before you move.
- **Model router** sends each prompt to a model chosen by difficulty, behind one deployment name. It can cut cost, but it makes behaviour and cost per question harder to predict and test. Check its current status (preview or GA) on [Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router) before you rely on it.
- **Local models** (Ollama, Foundry Local) are free per token and private, and much weaker than cloud models. Use them for development and offline demos. Never use local results to predict cloud quality.
- **The selection method, every time:** define the task and the bar, run the same golden set on each candidate, measure quality, p95 latency, tokens and cost, pick the cheapest that passes, write an ADR, and set a date to re-check.

## What changes in Fernhollow Assist

Nothing in the running app. You add measurement: the eval now records tokens and latency per question, and the starter turns result files into a model choice.

```mermaid
flowchart LR
    golden[[eval/golden.jsonl]] --> run[scripts/run_eval.py]
    subgraph candidates[Candidates, same code path]
        stub[stub model]
        local[Ollama llama3.2:3b]
        mini[Foundry: gpt-5.4-mini<br/>deployment 'chat']
        nano[Foundry: gpt-5.4-nano<br/>deployment 'chat-nano']
    end
    run --> candidates
    candidates --> results[(eval/results/*.json<br/>quality, tokens, p95 latency)]
    results --> compare[compare_results.py<br/>cost per question, monthly cost]
    compare --> adr[ADR: which model, which deployment type, review date]
```

## Tasks

### Task 01.1: Find every place the model is chosen

**Cost:** Local | **Time:** 20 min

1. Open [src/fernhollow/config.py](../../src/fernhollow/config.py) and find `chat_deployment`, `local_chat_model` and `azure_ai_token_scope`.
2. Open [src/fernhollow/factory.py](../../src/fernhollow/factory.py): see how `LLM_PROVIDER` picks the stub, Azure or a local server, and how the Azure base URL ends in `/openai/v1`.
3. Open [infra/modules/foundry.bicep](../../infra/modules/foundry.bicep) and [infra/main.parameters.json](../../infra/main.parameters.json): find the model name, version, deployment type, capacity and the `AZURE_AI_*` variables that set them.

**Check it worked:** you can name the three layers (azd variable, Bicep parameter, app setting) that decide which model answers, and say which one you change to try a different model without redeploying.

### Task 01.2: Two very different candidates, one test

**Cost:** Local | **Time:** 45 min

1. Run the stub: `python scripts/run_eval.py --profile stub --label stub`.
2. If you have Docker: `docker compose up -d`, wait for the models to download, then `python scripts/run_eval.py --profile local --label llama`.
3. Open both files in `eval/results/`. Compare `hit_rate` and `mrr` (retrieval) with `keyword_coverage`, `citation_rate` and `refusal_accuracy` (answers). Look at `avg_prompt_tokens`, `avg_completion_tokens` and `p95_latency_ms`.

**Check it worked:** you can explain why retrieval numbers can differ between the two runs (different embedding models) and why the stub reports 0 tokens. No Docker? Do step 1 and read a teammate's or the maintainer's local result instead.

### Task 01.3: Turn tokens into money and results into a choice

**Cost:** Local | **Time:** 45 min

1. Open `modules/01-foundry-and-models/starter/model_choice_starter.py`. Implement `request_cost`, `monthly_cost`, `peak_tokens_per_minute` and `choose_model`.
2. Run `pytest modules/01-foundry-and-models/starter -q` until it passes. The reference answer is `solution.py`; try first.
3. Use your functions: what does Fernhollow cost per month for 2,000 technicians asking 10 questions a working day on gpt-5.4-mini, and what TPM quota does the busiest hour need?

**Check it worked:** all starter tests pass, and your two numbers are close to 1,056 USD a month and about 147,000 TPM (assuming 2,200 tokens per question and 20% of a day's questions in the busiest hour). Write down which assumption moves the result most.

### Task 01.4: See your deployments in Foundry

**Cost:** Pay-as-you-go | **Time:** 20 min

Needs the `payg` profile from module 00, or your own Foundry resource (bring your own).

1. Open the [Foundry portal](https://ai.azure.com), pick the `ai-...` resource and its `fernhollow` project.
2. Open the deployments list. For `chat` and `embedding`, note the model, version, deployment type, capacity and upgrade option.
3. Compare with `foundry.bicep`. Then open the quota page for your region and note the TPM you have left for gpt-5.4-mini.

**Check it worked:** your notes match the Bicep, and you can say how much more traffic your current quota allows.

### Task 01.5: gpt-5.4-mini against gpt-5.4-nano, with numbers

**Cost:** Pay-as-you-go | **Time:** 40 min

1. In the Foundry portal, add a second deployment: model gpt-5.4-nano, name `chat-nano`, type Global Standard, small capacity (for example 10K TPM).
2. Run the eval on both, changing only the deployment (PowerShell: `$env:AZURE_AI_CHAT_DEPLOYMENT="chat-nano"`):

   ```bash
   python scripts/run_eval.py --profile payg --label mini
   AZURE_AI_CHAT_DEPLOYMENT=chat-nano python scripts/run_eval.py --profile payg --label nano
   ```

3. Compare with your functions:

   ```bash
   python modules/01-foundry-and-models/starter/compare_results.py \
     eval/results/payg-<date>-mini.json:gpt-5.4-mini eval/results/payg-<date>-nano.json:gpt-5.4-nano
   ```

4. Read three answers where the two models differ.

**Check it worked:** you have a table with quality, p95 latency, cost per 100 answers and monthly cost for both, and a one-line choice with the reason. Retrieval numbers should be identical (same index and embeddings); if they are not, find out why. Cost: under 0.50 USD. `azd down --force --purge` removes the extra deployment too.

### Task 01.6: Check quota and retirement before you commit

**Cost:** Free tier | **Time:** 15 min

1. Open the [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Find the retirement dates of gpt-5.4-mini and text-embedding-3-small.
2. Open the [quotas page](https://learn.microsoft.com/azure/foundry/openai/quotas-limits) and find your subscription's quota tier, or note that you do not know it yet.
3. Work out: if the chat model retires, what in Fernhollow must change, and what must be re-tested? (Hint: changing the embedding model is the harder case, because it means rebuilding the index.)

**Check it worked:** you have both dates, a "re-check by" date six months before the earlier one, and a short list of what a model change touches.

### Task 01.7: Write the deployment-type decision

**Cost:** Local | **Time:** 30 min

Scenario: Fernhollow signs a maintenance contract that says customer data must be processed inside the EU.

1. Read the deployment types table above and the [data residency notes](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).
2. Write an ADR in your fork (copy the format of [ADR 0001](../../docs/architecture/adr/0001-container-apps-for-the-api.md)): options (Global Standard, Data Zone Standard EU, Standard in one EU region, Provisioned), choice, consequences for quota, price, latency and failover.
3. Say what changes in `infra/` and which azd variable you set.

**Check it worked:** the ADR names a choice, at least two consequences you accept, and the exact settings (`AZURE_AI_CHAT_DEPLOYMENT_TYPE=DataZoneStandard` and `AZURE_LOCATION=swedencentral`), after you have checked on the [model region page](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) that the model is offered that way there.

### Task 01.8: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner how you choose a model for a new AI feature: the bar, the golden set, the four numbers (quality, latency, cost, quota), deployment type, and what you do when the model retires.

**Check it worked:** you covered all six points in about a minute, without notes.

## Common mistakes

- **Choosing by reputation.** "The biggest model is safest" often costs four times more for no measurable gain on your task.
- **Comparing models on different tests.** Same golden set, same retrieval, same profile, or the numbers mean nothing.
- **Sizing quota on the daily average.** Users arrive in waves; size on the busiest minute and plan for 429 responses (challenge C04.5).
- **Forgetting reasoning tokens.** They are output tokens, the expensive kind, and they do not appear in the answer text.
- **Auto-upgrading model versions in production** without an eval run.
- **Picking Global Standard without asking where data may be processed.**
- **Trusting local model results** to predict cloud results, or the other way round.

## Interview questions

1. How do you choose a model for a new generative AI feature?
2. When would you use Provisioned Throughput instead of Standard deployments?
3. What is the difference between Global Standard and Data Zone Standard, and why would a customer care?
4. Your model retires in six months. What do you do?
5. Estimate the monthly token cost of an assistant for 2,000 users.

<details>
<summary>Model answers</summary>

1. Start from the task and a quality bar agreed with the business. Build a golden set, run every candidate through the same pipeline, and measure quality, p95 latency, tokens and cost per question, plus available quota in the regions you need. Pick the cheapest model that clears the bar, record it in an ADR with the numbers, and set a review date.
2. When traffic is steady and high enough that reserved capacity is cheaper than paying per token, or when you need predictable latency that shared pay-as-you-go capacity cannot promise. PTU is billed per hour whether used or not, so model the break-even with real token counts first, and keep pay-as-you-go as overflow.
3. Global Standard may process a request in any Azure region and has the highest quota. Data Zone Standard keeps processing inside a data zone such as the EU or US. Data at rest stays in your geography for both. Customers with residency rules or contracts need Data Zone or regional types, and accept lower quota and sometimes later access to new models.
4. Pick candidate replacements now, run the golden set and safety tests on each, compare cost, choose, deploy side by side, switch traffic gradually, watch quality and cost, then remove the old one. If the embedding model changes, plan an index rebuild. Afterwards, add a standard so every team tracks retirement dates automatically.
5. Users x questions per day x working days x tokens per question x price. For example 2,000 x 10 x 22 x (2,000 input at 0.75 USD per 1M + 200 output at 4.50 USD per 1M) is about 1,056 USD a month for gpt-5.4-mini tokens, before search, hosting and monitoring. Then say which assumption you would measure first.

</details>

## Clean up

If you deployed for tasks 01.4 and 01.5: `azd down --force --purge`. It deletes the Foundry resource and every deployment on it, including `chat-nano`.

## Next

Pick a [challenge](CHALLENGES.md). Module 02 covers prompt engineering and structured outputs: making the model's answers predictable enough for code to use.
