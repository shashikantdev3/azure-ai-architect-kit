# Choose your setup

**New here? Take the stub.** It needs only Python, costs nothing and is enough for the main tasks: `python scripts/start.py`. All setups run the same code, so you can switch at any time.

| You have | Take | It costs |
|---|---|---|
| A computer | **Stub**: a simple stand-in plays the AI model | nothing |
| Also Docker, and 8 GB of free memory | **Local**: a small real model on your computer | nothing |
| An Azure free account | **Free**: a local model, and the search in Azure | about nothing |
| A subscription in which you may create things | **Payg**: everything in Azure | about 5 USD a month while it exists, plus about 0.22 USD for 100 questions |
| An AI model or a search service that already runs | **Bring your own** | what you use |

The rest of this page is for looking things up: two larger setups, which module works where, and how to connect what you already have.

## All setups in detail

| Path | What you need | What it costs | How you start |
|---|---|---|---|
| **1. Stub** (no Azure, no Docker) | Python 3.12 | 0 | `python scripts/run_local.py --mode stub` |
| **2. Local** (everything on your machine) | Docker Desktop, about 8 GB free RAM and 4 GB disk; or Ollama / Foundry Local installed natively | 0 | `docker compose up -d --build` |
| **3. Azure free account** (`free` profile) | Azure free account (needs a card), plus path 2 for the model | about 0 (free tiers) | `azd provision` with `DEPLOYMENT_PROFILE=free` |
| **4. Your own subscription, new resources** (`payg` profile) | Any subscription where you can create resources and have model quota: pay-as-you-go, Visual Studio subscription credit, a team, enterprise or shared subscription | about 5 USD a month idle plus tokens; under 1 USD per study session | `azd up` |
| **5. Bring your own resources** | An existing Foundry or Azure OpenAI deployment and/or an existing AI Search service, and roles on them | Only what those resources already cost you, plus about 5 USD a month for the app if you deploy it | `azd up` with `AZURE_EXISTING_*` values, or `run_local.py --mode env` with a `.env` file |
| **6. Secure** (`secure` profile) | As path 4 | about 120 USD a month while it exists | `azd up` with `DEPLOYMENT_PROFILE=secure` |
| **7. Full** (`full` profile, bigger budgets) | As path 4, with budget for production-sized resources | roughly 200 USD a month or more before usage (estimate) | `azd up` with `DEPLOYMENT_PROFILE=full`, then raise any size you like |

Notes:

- Credit-based subscriptions (free trial, Visual Studio credit) may have little or no model quota. Check quota in the Foundry portal first, or use path 5 with a shared endpoint.
- Paths can be mixed. For example: your own Azure OpenAI deployment for models (path 5) with a local Qdrant index (path 2). Set `LLM_PROVIDER=azure` and `SEARCH_PROVIDER=qdrant` in `.env`.
- **C# instead of Python:** path 1 also works with the .NET 10 SDK and no Python (`src/dotnet/README.md` in the repo). Deploying the .NET API with azd is not wired yet: `azd up` deploys the Python API on every path. The switch lands after the live Python deploy check passes; until then .NET runs locally and in CI. The module tasks and starters are Python for now; C# starters are next.
- Nothing is capped for the sake of it. The small defaults in `free` and `payg` (model capacity, replicas, log cap, budget) are safety defaults; every one is a setting. See [profiles.md](profiles.md#sizes-and-caps).

## Which modules each path supports

Legend: **Yes** = the whole module. **Most** = all tasks except the Azure-only ones, which are marked in the module and are optional in modules 06 to 10. **Read** = you can read and design, but not run it. Modules 11 to 14 and 16 are still being written, and 15 is an outline. Their rows show the plan.

| Module | 1 Stub | 2 Local | 3 Free | 4 / 5 Own subscription or resources | 6 Secure | 7 Full |
|---|---|---|---|---|---|---|
| 00 Setup and cost safety | Most | Most | Yes | Yes | Yes | Yes |
| 01 Models and model selection | Most (6 of 8 tasks) | Most (local models) | Most | Yes | Yes | Yes (adds PTU) |
| 02 Prompts and structured outputs | Most (stub shows the fallback path) | Yes (schema following varies by model) | Yes | Yes | Yes | Yes |
| 03 Embeddings and vector search | Most (6 of 7 tasks; hashing embeddings, not real meaning) | Yes (local embedding model) | Yes | Yes | Yes | Yes |
| 04 RAG pipeline | Most | Yes | Yes | Yes | Yes | Yes |
| 05 Advanced RAG | Most (5 of 7 tasks) | Most (no semantic ranker) | Yes (semantic ranker on Free not confirmed) | Yes | Yes | Yes |
| 06 Tools and agents | Most | Yes (model with tool calling) | Yes, with the local model | Yes | Yes | Yes |
| 07 Multi-agent and human approval | Most | Yes | Yes, with the local model | Yes | Yes | Yes |
| 08 MCP and A2A | Yes | Yes | Yes | Yes | Yes | Yes |
| 09 Evaluation and safety | Most | Most (no Prompt Shields) | Most | Yes | Yes | Yes |
| 10 Observability | Most (traces in the terminal) | Most | Most | Yes | Yes | Yes |
| 11 Identity and security | Read | Read | Most | Most | Yes | Yes |
| 12 AI gateway | Read | Read | Read | Yes (API Management Developer, about 48 USD a month) | Yes | Yes (larger tiers) |
| 13 LLMOps and CI/CD | Yes (stub eval gate) | Yes | Yes | Yes (real-model gate) | Yes | Yes |
| 14 Data for AI | Read | Most (emulator, to be confirmed) | Yes (Cosmos DB free tier) | Yes | Yes | Yes |
| 15 Architecture practice | Yes | Yes | Yes | Yes | Yes | Yes |
| 16 Bridge to low-code | Read | Read | Read | Needs a Copilot Studio licence | Needs licence | Needs licence |

## Bring your own resources, step by step

### With azd (the app runs in Azure, your models and/or search)

```bash
azd env new fh-byo
azd env set DEPLOYMENT_PROFILE payg
azd env set AZURE_EXISTING_OPENAI_ENDPOINT https://<your-resource>.openai.azure.com
azd env set AZURE_AI_CHAT_DEPLOYMENT <your chat deployment name>
azd env set AZURE_AI_EMBEDDING_DEPLOYMENT <your embedding deployment name>
azd env set EMBEDDING_DIMENSIONS 1536
# optional: let the template grant your app access (you need rights to assign roles there)
azd env set AZURE_EXISTING_AI_RESOURCE_ID /subscriptions/<id>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<name>
# optional: existing search too
azd env set AZURE_EXISTING_SEARCH_ENDPOINT https://<your-search>.search.windows.net
azd env set AZURE_EXISTING_SEARCH_RESOURCE_ID /subscriptions/<id>/resourceGroups/<rg>/providers/Microsoft.Search/searchServices/<name>
azd up
```

No models (or search service) are created. If you leave out a resource ID, the hook prints your app's identity ID so the resource owner can grant the roles.

### Without azd (everything runs on your machine)

1. Copy `.env.example` to `.env` and fill in your endpoints and deployment names.
2. Sign in: `az login` or `azd auth login`.
3. `python scripts/run_local.py --mode env`, or run the eval with `python scripts/run_eval.py --profile env --ingest`.

### Roles you need on existing resources

| Resource | Your account (to build the index and test) | The app's identity |
|---|---|---|
| Foundry / Azure OpenAI | Foundry User, Cognitive Services OpenAI User | Cognitive Services OpenAI User |
| AI Search | Search Index Data Contributor, Search Service Contributor | Search Index Data Reader |

A model from another maker than OpenAI needs the wider role **Cognitive Services User** instead ([Microsoft Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/configure-entra-id), page dated 2026-08-31). The kit does not assign that role, so ask the owner of the resource.

Keys are never used. If an existing resource only allows keys (local auth on, no role-based access), ask its owner to enable Entra ID access; the kit will not store a key.
