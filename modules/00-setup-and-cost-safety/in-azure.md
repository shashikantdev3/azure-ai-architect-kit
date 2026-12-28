# Module 00, second part: the same app in Azure

Optional. You need an Azure account and about 90 minutes. Do the tasks on your computer first: [module 00](README.md).

**Nobody has run these steps on a real subscription yet.** They are written from Microsoft's documentation, and every file is checked automatically. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues). [What is proven](../../docs/verification.md).

| You have | Do these tasks | Cost |
|---|---|---|
| A free account | 00.4, then 00.6 | about 0 |
| Your own subscription, or one from your team | 00.5, then 00.6 | under 1 USD for one session |
| An AI model or a search service that already runs | 00.7 | the few questions you ask |

There are two larger setups, `secure` and `full`. They cost 100 USD a month or more, so leave them for later: [choose your setup](../../docs/choose-your-setup.md).

## What you deploy

```mermaid
flowchart TB
    subgraph laptop[Your machine]
        stub[stub: a simple stand-in]
        local[local: a small real model in Docker]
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

| In the drawing | Its job | Older names you may meet |
|---|---|---|
| Foundry models | Runs the AI models | Microsoft Foundry was called Azure AI Studio and Azure AI Foundry |
| AI Search | Finds the right pieces of text | Azure Search, Azure Cognitive Search. Since November 2026 also "Foundry IQ" |
| Container App | Runs our app and stops it when nobody asks | none |
| App Insights | Records what happened | none |

Everything signs in with **Microsoft Entra ID**, which was called Azure Active Directory. All names: [old and new names](../../docs/service-names.md).

## Tasks

First, for every setup: install **azd**, Microsoft's tool that creates and deletes everything in Azure with one command ([how](../../docs/deployment-guide.md)). Then sign in with `azd auth login`. Your browser opens.

### Task 00.4: Provision the free profile

**Cost:** Free tier | **Time:** 30 min

Here only the search runs in Azure. The AI model runs on your own computer, in Docker, so it costs nothing.

1. Start Docker Desktop. Then start the model on your computer. The first time this downloads a few gigabytes.

   ```bash
   docker compose up -d ollama ollama-pull
   ```

   You already use Ollama without Docker? Then pull `llama3.2:3b` and `nomic-embed-text` there.
2. Create the search service and start the app. azd asks for your subscription and a region:

   ```bash
   azd env new fh-free
   azd env set DEPLOYMENT_PROFILE free
   azd provision
   python scripts/run_local.py --mode free
   ```

**Check it worked:** the chat page answers; in the Azure portal, your search service has an index called `fernhollow-docs`.

### Task 00.5: Deploy the payg profile

**Cost:** Pay-as-you-go | **Time:** 30 min

1. Check your **quota**: how much of a model your subscription may use in one region. A new or free subscription may have none, and then the deployment fails. In the [Foundry portal](https://ai.azure.com), open **Quotas** and look for `gpt-5.4-mini` and `text-embedding-3-small`. No quota, but your team already has a model? Do task 00.7 instead.
2. Create everything and start the app. azd asks for your subscription and a region:

   ```bash
   azd env new fh-dev
   azd env set DEPLOYMENT_PROFILE payg
   azd up
   ```

3. While it runs, you can look at `infra/main.bicep`. That file lists everything that is created.
4. Open the URL from `azd env get-value SERVICE_API_URI`.

**Check it worked:** `/health` shows `"llm_provider": "azure"`, and answers cite sources. In the portal, Cost Management, Budgets lists your budget.

### Task 00.6: Tear down and prove it is gone

**Cost:** Free tier | **Time:** 10 min

1. Run `azd down --force --purge`. First a small script of the kit prints what will be deleted and what will stay. Read it.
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

## Clean up

`azd down --force --purge` for Azure; `docker compose down -v` for the local stack.
