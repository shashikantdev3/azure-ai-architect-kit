# Module 00: Setup, cost safety and profiles

**You will build:** a working Fernhollow Assist on your machine, then in Azure, and a habit of tearing it down.
**Time:** about 2 hours. **Cost:** Local, then Free tier or Pay-as-you-go (under 1 USD). **Week:** 0.
**Certifications:** AZ-305 (design governance, cost), AI-103 (plan and manage an Azure AI solution).

## The idea in plain English

Cloud AI is like a hire car with a meter that runs while it is parked. Before you learn to drive it fast, learn three things: how to start it, how much the meter charges, and how to hand it back.

This kit gives you one command to start (`azd up`), a clear price list for every option ([docs/costs.md](../../docs/costs.md)), and one command to hand it back (`azd down --force --purge`). It also gives you **profiles**: the same app can run fully on your laptop, half in Azure on free tiers, fully in Azure, or fully in Azure with private networking.

## Choose your setup

Pick the path that matches what you have. You can switch at any time, and you can mix paths (for example, your own model endpoint with a local index).

| Path | What you need | What it costs | Modules it supports |
|---|---|---|---|
| Stub | Python 3.12 | 0 | 00 and 04 (most tasks), 13, 15 |
| Local (Docker) | Docker, about 8 GB free RAM | 0 | Most tasks in 00 to 10 and 13 to 15 |
| Azure free account (`free`) | Free account + a local model | about 0 | As Local, plus real AI Search |
| Your own subscription (`payg`) | Pay-as-you-go, Visual Studio credit, or a team, enterprise or shared subscription, with model quota | about 5 USD a month idle + tokens | All except 16 (licence) |
| Bring your own resources | Existing Foundry / Azure OpenAI and/or AI Search | What they already cost | All except 16 (licence) |
| Secure (`secure`) | As payg | about 100 to 200 USD a month while it exists | All |
| Full (`full`) | As payg, bigger budget | roughly 200 USD a month or more | All, production-sized |

Per-module detail: [docs/choose-your-setup.md](../../docs/choose-your-setup.md).

In this module: tasks 00.1 to 00.3 work on every path; 00.4 is for the free account; 00.5 for your own subscription; 00.7 for bring-your-own resources.

## Architect depth

- **Infrastructure as code is the contract.** Everything in Azure comes from `infra/` (Bicep). If it is not in code, it does not exist. That makes environments repeatable and teardown complete.
- **azd glues it together.** `azure.yaml` names the service (`api`), where its code is, how to build it (remote build in Azure Container Registry, so no local Docker), and the **hooks** that run before and after provisioning. Bicep outputs become environment values in `.azure/<env>/.env`, which hooks and local runs read.
- **Profiles are a cost and risk decision, not a code fork.** One Bicep template uses conditions: `free` skips models and the app, `secure` adds a VNet and private endpoints. Read [ADR 0004](../../docs/architecture/adr/0004-profiles-and-local-models.md).
- **Cost controls are layered:** small model capacity, max 2 replicas, a 1 GB/day log cap, a budget with alerts, and teardown. A budget alone stops nothing. These are safe defaults, not limits: the `full` profile and the settings in [profiles.md](../../docs/profiles.md#sizes-and-caps) raise or remove every one of them, including provisioned throughput (PTU) for the chat model.
- **Bring your own beats duplicate:** in a real organisation you usually reuse a shared, governed model endpoint and search service rather than creating new ones. The kit supports that with `AZURE_EXISTING_*` settings or a `.env` file, and grants roles on existing resources only when you give their resource IDs.
- **The free reality (Dec 2026):** a free account cannot deploy Foundry models; old cheap models are deprecated for new subscriptions; one free AI Search service per subscription. Sources: [research notes](../../docs/research-notes.md).
- **Identity from day one:** keys are off on Search and Foundry. Everything signs in with Entra ID. See [ADR 0005](../../docs/architecture/adr/0005-identity-only-no-keys.md).

## What you deploy

```mermaid
flowchart TB
    subgraph laptop[Your machine]
        stub[stub: fake model, in-memory index]
        local[local: Ollama + Qdrant in Docker]
    end
    subgraph azure[Azure resource group]
        search[(AI Search)]
        foundry[Foundry models]
        app[Container App]
        mon[App Insights + budget]
    end
    laptop -. free profile: local model + cloud index .-> search
    app --> search
    app --> foundry
```

## Tasks

### Task 00.1: Run Fernhollow Assist with no cloud at all

**Cost:** Local | **Time:** 15 min

1. Install Python 3.12 and Git. Fork this repo on GitHub, then clone your fork.
2. Create a virtual environment and install the tools:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
   pip install --only-binary :all: -r requirements-dev.txt
   ```

3. Start the app in stub mode: `python scripts/run_local.py --mode stub`
4. Open <http://localhost:8000> and click the three suggested questions.

**Check it worked:** the badge at the top right says `stub - stub / memory`, and each answer lists at least one source.

### Task 00.2: Run the same checks as CI

**Cost:** Local | **Time:** 10 min

1. Stop the app (Ctrl+C).
2. Run `python scripts/check.py`.
3. Read the output: lint, format, unit tests, cost labels, links, no-keys, stub eval and the docs build.

**Check it worked:** the last line says `0 failed`. If Bicep is not installed, the Bicep step says "skipped"; that is fine, CI runs it.

### Task 00.3: Read the cost model before you spend

**Cost:** Local | **Time:** 15 min

1. Read [docs/costs.md](../../docs/costs.md) and [docs/profiles.md](../../docs/profiles.md).
2. Write down, in your own words: which resource in `payg` costs money while idle, and roughly how much 100 questions cost.
3. Decide your profile: `free` if you only have a free account, `payg` if you have a subscription with model quota, or bring your own resources (task 00.7).

**Check it worked:** you can answer "what costs money when nobody is using the app?" (the Container Registry, about 5 USD a month, and in `secure` also AI Search Basic and private endpoints).

### Task 00.4: Provision the free profile

**Cost:** Free tier | **Time:** 30 min

Skip this if you go straight to `payg`.

1. Install azd (see [deployment guide](../../docs/deployment-guide.md)) and run `azd auth login`.
2. Start a local model: `docker compose up -d ollama ollama-pull`, or install Ollama and pull `llama3.2:3b` and `nomic-embed-text`.
3. Run:

   ```bash
   azd env new fh-free
   azd env set DEPLOYMENT_PROFILE free
   azd provision
   python scripts/run_local.py --mode free
   ```

**Check it worked:** the chat page answers; in the Azure portal, your search service has an index called `fernhollow-docs`.

### Task 00.5: Deploy the payg profile

**Cost:** Pay-as-you-go | **Time:** 30 min

1. Confirm you have model quota or a shared endpoint ([profiles.md](../../docs/profiles.md)).
2. Run:

   ```bash
   azd env new fh-dev
   azd env set DEPLOYMENT_PROFILE payg
   azd up
   ```

3. While it runs, open `infra/main.bicep` and match each resource you see in the portal to its module.
4. Open the URL from `azd env get-value SERVICE_API_URI`.

**Check it worked:** `/health` shows `"llm_provider": "azure"`, and answers cite sources. In the portal, Cost Management, Budgets lists your budget.

### Task 00.6: Tear down and prove it is gone

**Cost:** Free tier | **Time:** 10 min

1. Run `azd down --force --purge` and read what the predown hook prints.
2. In the portal, check the resource group is gone.
3. The next day, check Cost analysis for your subscription.

**Check it worked:** no resource group `rg-<your env>` exists, and the Foundry account does not appear under deleted resources.

### Task 00.7: Point the kit at resources you already have

**Cost:** Pay-as-you-go | **Time:** 20 min

For learners who already have a Foundry or Azure OpenAI deployment, or an AI Search service. You only pay for the tokens you use on them.

1. Check your account has the roles in [docs/choose-your-setup.md](../../docs/choose-your-setup.md#roles-you-need-on-existing-resources).
2. Copy `.env.example` to `.env`. Set `LLM_PROVIDER=azure`, your `AZURE_OPENAI_ENDPOINT`, your two deployment names and `EMBEDDING_DIMENSIONS`. For the index, either `SEARCH_PROVIDER=azure` with your `AZURE_SEARCH_ENDPOINT`, or `SEARCH_PROVIDER=qdrant` with the local Qdrant container.
3. Run `az login` (or `azd auth login`), then `python scripts/run_eval.py --profile env --ingest`.
4. Start the app with `python scripts/run_local.py --mode env` and ask a question.

**Check it worked:** the eval writes `eval/results/env-<date>.json` with a hit rate, and `/health` shows your providers. To run the app in Azure against the same resources instead, use the `azd env set AZURE_EXISTING_...` steps in the same doc.

## Common mistakes

- **Leaving it running.** Set a phone reminder to run `azd down --force --purge` at the end of every session.
- **Using `azd up` with the free profile.** Use `azd provision`; there is no app to deploy.
- **East US 2.** New AI Search services cannot be created there right now. Use `eastus` or `swedencentral`.
- **Two Free search services.** Only one is allowed per subscription. Use `AZURE_SEARCH_SKU=basic` or delete the old one.
- **Committing `.azure/`.** It holds your subscription details. It is in `.gitignore`; keep it there.

## Interview questions

1. How do you stop a training or dev environment from running up a large bill?
2. Why turn off API keys on Azure AI services, and what replaces them?
3. What does `azd down --purge` do that deleting the resource group does not?
4. How would you give 20 engineers access to models without each needing quota?

<details>
<summary>Model answers</summary>

1. Layers: small capacity and replica limits in IaC, a budget with alerts (which only warn), tags for cost analysis, scale to zero, and above all automated teardown or expiry. Make teardown one command and make it a habit; for shared subscriptions, add Azure Policy for allowed SKUs and a scheduled clean-up of expired resource groups.
2. Keys are shared secrets that leak through code and logs and bypass role checks. Replace them with Entra ID: managed identities for apps and people's own sign-in, with least-privilege roles such as Search Index Data Reader and Foundry User. Set `disableLocalAuth` so keys cannot be used at all.
3. Several Azure AI resources are soft-deleted and keep their name (and sometimes quota) for days. `--purge` deletes them permanently so nothing lingers and you can redeploy with the same names.
4. Run one shared Foundry project with the quota, put API Management in front with a token limit per team, and give each engineer's app identity the Foundry User role. This kit supports it with `AZURE_EXISTING_OPENAI_ENDPOINT`; module 12 adds the gateway.

</details>

## Clean up

`azd down --force --purge` for Azure; `docker compose down -v` for the local stack.

## Next

Module 04 builds on this baseline: [RAG pipeline end to end](../04-rag-pipeline/README.md). Then try this module's [challenges](CHALLENGES.md).
