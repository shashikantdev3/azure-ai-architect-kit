# Costs and cost safety

| Setup | While it exists | When you use it |
|---|---|---|
| On your computer | 0 | 0 |
| `free`: only the search runs in Azure | about 0 | about 0 |
| `payg`: everything runs in Azure, the normal setup | about 5 USD a month | about 0.22 USD for 100 questions |
| `secure`: the same, in a private network | about 120 USD a month | the same |
| `full`: like `secure`, and you may choose larger sizes | 200 USD a month or more | the same |

You pay while the resources exist, also when nobody uses them. So delete them after each session. A budget alert warns you, but it stops nothing. All prices are estimates from Microsoft's price list, because nobody has deployed the kit yet.

The rest of this page is for the person who sets it up.

## Where the prices come from

Prices are USD list prices from the Azure Retail Prices API, checked on **3 December 2026**; the prices in the preprovision estimate were checked again on 25 December 2026 (sources in [research-notes.md](research-notes.md)). Your price depends on region, currency, agreement and offers. Always check the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/).

Before each deployment, the kit prints an estimate for the setup that you chose. Its prices are in `scripts/hooks/cost_prices.json`; change them, and the date in that file, when you change this page. The estimate leaves out what you use, unknown prices, and resources that you already had.

## The rules

1. **You also pay while nobody uses it.** Some resources charge for every hour in which they exist.
2. **Budgets alert, they do not stop.** A budget is created for you, but only teardown stops spending.
3. **Tear down after every session:** `azd down --force --purge`.
4. **Check the next day** in the Azure portal: Cost Management, Cost analysis, filtered to your resource group.

## Cost model per profile

### stub and local: 0

Everything runs on your machine. Your cost is electricity and about 3 GB of disk for local models.

### free: about 0

| Resource | Tier | Price | Note |
|---|---|---|---|
| AI Search | Free | 0 | One per subscription; 50 MB, 3 indexes |
| Log Analytics + Application Insights | Pay per GB | First 5 GB a month free | Daily cap 1 GB set by the template |
| Budget | | 0 | |

The free account itself: 200 USD credit for 30 days, then you must move to pay-as-you-go or the services are disabled. Free-tier services stay free after you upgrade.

### payg: about 5 USD a month idle, plus tokens

| Resource | Tier | Idle cost | Usage cost |
|---|---|---|---|
| Container Registry | Basic | about 5 USD a month (0.1666 a day) | |
| Container Apps | Consumption | 0 (scales to zero) | Free grant: 180,000 vCPU-seconds, 360,000 GiB-seconds, 2M requests a month |
| AI Search | Free (default) | 0 | Basic is about 74 USD a month if you cannot use Free |
| Foundry models | Global Standard | 0 | Per token, see below |
| Log Analytics | Pay per GB | 0 | 5 GB a month free, then 2.30 USD per GB in East US |

**Token prices (per 1M tokens):**

| Model | Input | Output |
|---|---|---|
| gpt-5.4-mini (default chat) | 0.75 USD | 4.50 USD |
| gpt-5.4-nano (cheaper option) | 0.20 USD | 1.25 USD |
| text-embedding-3-small | 0.02 USD | n/a |

**Worked example.** Indexing the sample documents is about 10,000 tokens of embeddings: well under 1 cent. One question uses about 2,000 input tokens (system prompt plus 4 chunks) and 150 output tokens: about 0.0022 USD. **100 questions cost about 0.22 USD.** Running the module 04 eval (37 questions) twice: about 0.16 USD.

So a learner who deploys for a 3-hour session, asks 100 questions and tears down pays well under 1 USD.

### secure: about 120 USD a month while it exists

| Resource | Why it costs more | Price |
|---|---|---|
| AI Search | Basic is required for a private endpoint | about 74 USD a month |
| Private endpoints (2) | Search and Foundry | about 7.30 USD a month each, plus 0.01 USD per GB |
| Network of the Container Apps environment | With your own VNet, Azure adds two public IPs and a load balancer and bills them to you | about 25.50 USD a month |
| Everything in payg | | as above |

A full day costs about 4 USD. A forgotten week costs about 30 USD. **Deploy, test and tear down on the same day.**

### full: roughly 200 USD a month or more

For people with a bigger budget who want production-sized defaults. Estimate before usage; check the calculator for your region.

| Resource | full default | Price |
|---|---|---|
| AI Search | Basic, 2 replicas | about 147 USD a month (73.73 per replica) |
| Container Apps | 1 to 10 replicas of 1 vCPU / 2 GiB, always warm | one always-on replica costs about 24 USD a month when idle and about 79 USD when busy all month |
| Container Registry | Basic | about 5 USD a month |
| Log Analytics | no daily cap | 5 GB a month free, then 2.30 USD per GB in East US |
| Models | as payg, unless you choose provisioned throughput | per token |

Every one of these is a setting ([profiles.md](profiles.md#sizes-and-caps)), so `full` can be as large as your budget allows: Standard search tiers, more partitions, bigger replicas.

### Provisioned throughput (PTU)

Set `AZURE_AI_CHAT_DEPLOYMENT_TYPE` to `GlobalProvisionedManaged` (or a Data Zone or regional provisioned type) and `AZURE_AI_CHAT_CAPACITY` to the number of PTUs. PTUs are **reserved capacity billed per hour whether you use them or not**, with a minimum number of PTUs per model. They give predictable latency for steady, high traffic; they are not a saving for a training environment. For gpt-5.4-mini the smallest Global deployment is 15 PTUs at 1.00 USD an hour each in East US, about 10,950 USD a month (checked 25 December 2026). Check the [provisioned throughput docs](https://learn.microsoft.com/azure/foundry/openai/concepts/provisioned-throughput) before you deploy. The preprovision hook prints a warning when you choose a provisioned type.

### Bring your own resources

When you point the kit at an existing model endpoint or search service, the kit creates nothing for them. You pay their owner's usual rates for the tokens and queries you use. In `payg` the kit still creates the app, the registry (about 5 USD a month) and monitoring.

### Labs of the later modules

Modules 06 to 16 run on your computer. These parts are optional and create their own resource group, so removing them never touches your main environment.

| Lab | Main cost | If you forget it for a day |
|---|---|---|
| Module 11, `labs/private-network` | Private endpoint 0.01 USD an hour, a small container for seconds | about 0.30 USD |
| Module 12, `labs/gateway` | API Management Basic v2, about 150 USD a month, by the hour | about 5 USD |
| Module 14, `labs/cosmos` | 0 in the free tier (one per subscription) | 0, or about 0.77 USD without the free tier |
| Module 11, `secure` profile | See above | about 4 USD |

**Module 16, optional task with Copilot Studio:** a trial costs nothing and is enough for testing. Without a trial you pay in Copilot Credits, 0.01 USD each ([meters](https://learn.microsoft.com/power-platform/admin/pay-as-you-go-meters), page dated 2026-10-14). We estimate 5 to 7 credits for a question with one tool call. Two things change this a lot. With a reasoning model, one message can cost more than 100 credits ([rates](https://learn.microsoft.com/microsoft-copilot-studio/requirements-messages-management), 2026-11-24). And with the Microsoft Copilot harness, building and testing cost credits too.

## Cost safety built into the template

- Budget on the resource group: alerts at 50% and 80% of actual spend and 100% of forecast, sent to subscription Owners (and `ALERT_EMAIL` if you set it). Default amount: 20 in free and payg, 300 in secure, 1000 in full (in your billing currency). Change it with `azd env set BUDGET_AMOUNT 50`, or turn it off with `azd env set ENABLE_BUDGET false`.
- Log Analytics daily cap of 1 GB (no cap in `full`).
- Container Apps maximum 2 replicas (10 in `full`).
- Model capacity of 30K tokens per minute per deployment, which also caps how fast you can spend.
- All of these are defaults you can change: [profiles.md](profiles.md#sizes-and-caps).
- Tags `azd-env-name`, `project` and `profile` on every resource, for cost analysis.

Budgets are not supported on some subscription types (for example Azure for Students). If provisioning fails on the budget, run `azd env set ENABLE_BUDGET false` and set an alert yourself in the portal.
