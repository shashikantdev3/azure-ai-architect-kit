# Module 01, architect depth: Foundry, models and model selection

For your second visit, after the tasks in [module 01](README.md). You need this page when you design such a system for real users, or before an interview.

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

## Practise

### Task 01.8: Write the decision about where data is processed

**Cost:** Local | **Time:** 30 min

Fernhollow signs a contract that says: customer data must be processed inside the EU.

1. Read the table with the deployment types above.
2. Write a one-page decision, in the form of [ADR 0001](../../docs/architecture/adr/0001-container-apps-for-the-api.md). The options are Global Standard, Data Zone Standard in the EU, Standard in one EU region, and Provisioned. Say what each one means for quota, price and speed.
3. Name the settings that change.

**Check it worked:** the page names one choice, two disadvantages that you accept, and the settings `AZURE_AI_CHAT_DEPLOYMENT_TYPE=DataZoneStandard` and `AZURE_LOCATION=swedencentral`. Before you rely on it, look up on the [model region page](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) that the model is offered there in that way.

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

## Exam skills

AI-103 (choose, deploy and manage models), AZ-305 (design for cost and data residency).
