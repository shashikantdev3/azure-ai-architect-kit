# Azure AI Architect Kit

**A hands-on path from AI engineer to AI architect on Azure: build, deploy and defend production AI with one `azd up`.**

[![CI](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/ci.yml)
[![Deploy test](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/deploy-test.yml/badge.svg)](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/deploy-test.yml)
[![Docs](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/workflows/docs.yml/badge.svg)](https://shashikantdev3.github.io/azure-ai-architect-kit/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> Community project, not affiliated with or endorsed by Microsoft.

This repo is two things at once:

1. **A working reference solution.** *Fernhollow Assist* is a RAG assistant for a fictional wind turbine maintenance company. It runs on Microsoft Foundry (formerly Azure AI Foundry), Azure AI Search (now branded Foundry IQ) and Azure Container Apps, with managed identity everywhere and no keys. It comes with architecture docs, decision records, a threat model, a cost model and evaluation results.
2. **A course with challenges.** Seventeen modules take you from your first model call to multi-agent systems, MCP, an AI gateway, private networking and architecture reviews. Every module ends with open-ended **challenges** that you build in your fork and send back as a pull request.

If you hold AI-103 but have not yet built RAG, agents or MCP for real, this is for you.

---

## What you get after `azd up`

A chat page that answers questions from Fernhollow's manuals, safety procedures and policies, with citations:

```text
You:   What is the wind speed limit for climbing the tower?
Fernhollow Assist:  Climbing is not allowed when the 10-minute average wind speed at hub
                    height is above 15 m/s [1].
       [1] Climbing and Weather Limits > Wind speed limits (climbing-and-weather-limits.md)
```

```mermaid
flowchart LR
    user([Technician]) -->|HTTPS| app[Fernhollow Assist API + chat page<br/>Azure Container Apps]
    app -->|Entra ID token| models[Microsoft Foundry<br/>gpt-5.4-mini, text-embedding-3-small]
    app -->|Entra ID token, hybrid query| search[(Azure AI Search<br/>fernhollow-docs index)]
    app -.->|OpenTelemetry| monitor[Application Insights]
    docs[[Synthetic manuals<br/>data/docs]] -->|ingest: chunk + embed| search
```

The full picture, with the C4 diagrams and design decisions, is in [docs/architecture](docs/architecture/README.md).

---

## Choose your setup

Use whatever you have: no Azure at all, a free account, your own subscription, or resources you already run. Every path runs the same code, and you can mix them (for example your own Azure OpenAI deployment with a local index).

| Path | What you need | What it costs | Modules it supports |
|---|---|---|---|
| **Stub** | Python 3.12 | 0 | 00 and 04 (most tasks), 13, 15; read the rest |
| **Local** (Docker: Ollama + Qdrant) | Docker, about 8 GB free RAM | 0 | Most tasks in 00 to 10 and 13 to 15 |
| **Azure free account** (`free` profile) | Free account + a local model | about 0 | As Local, plus real AI Search |
| **Your own subscription, new resources** (`payg`) | Pay-as-you-go, Visual Studio credit, or a team, enterprise or shared subscription, with model quota | about 5 USD a month idle + tokens | All except 16 (licence) |
| **Bring your own resources** | Existing Foundry / Azure OpenAI deployments and/or AI Search | What they already cost you | All except 16 (licence) |
| **Secure** (`secure`) | As payg | about 100 to 200 USD a month while it exists | All, including private networking in 11 |
| **Full** (`full`, bigger budgets) | As payg | roughly 200 USD a month or more | All, with production-sized defaults and PTU |

**Prefer C#?** The same app runs on .NET 10 in `src/dotnet`, locally with no Azure account (stub) and in CI ([how to run it](src/dotnet/README.md)). Deploying it with azd comes after the live Python deploy check; today `azd up` deploys the Python API. The module starters are Python for now; C# starters are next.

The full table per module, and how to point the kit at existing resources: [docs/choose-your-setup.md](docs/choose-your-setup.md). Every size, cap and budget is a setting: [docs/profiles.md](docs/profiles.md). Costs: [docs/costs.md](docs/costs.md).

## Quick start

**Try it in two minutes, no Azure, no Docker:**

```bash
pip install --only-binary :all: -r requirements-dev.txt
python scripts/run_local.py --mode stub     # then open http://localhost:8000
```

**Deploy to Azure (payg):**

```bash
azd auth login
azd env new fernhollow-dev
azd env set DEPLOYMENT_PROFILE payg
azd up                                      # about 10 to 15 minutes
azd down --force --purge                    # when you are done, every time
```

Step-by-step guide for every profile, including free and local: [docs/deployment-guide.md](docs/deployment-guide.md).

> **Cost warning.** You pay for what you deploy. A budget alert is created for you, but alerts do not stop spending. Tear down after each session. See [docs/costs.md](docs/costs.md).

---

## Learning path

Each module has the concept in plain English, then architect depth, a diagram, tasks with a cost label and time, how to check your work, common mistakes, interview questions and challenges.

| # | Module | You build | Cost | Week | Status |
|---|---|---|---|---|---|
| 00 | [Setup, cost safety and profiles](modules/00-setup-and-cost-safety/README.md) | Deploy and tear down the baseline | Local / Free tier | 0 | Ready |
| 01 | [Foundry, models and model selection](modules/01-foundry-and-models/README.md) | Choose a model with numbers: quality, latency, cost, quota | Local + Pay-as-you-go | 1 | Ready |
| 02 | [Prompt engineering and structured outputs](modules/02-prompts-and-structured-outputs/README.md) | Strict JSON answers, a schema checker, a safe parser | Local + Pay-as-you-go | 2 | Ready |
| 03 | [Embeddings and vector search](modules/03-embeddings-and-vector-search/README.md) | Vector, BM25 and hybrid (RRF) search by hand, index sizing | Local + Free tier | 2 | Ready |
| 04 | [RAG pipeline end to end](modules/04-rag-pipeline/README.md) | Ingest, index, retrieve, answer with citations | Free tier + Pay-as-you-go | 3 | Ready |
| 05 | [Advanced RAG and retrieval evaluation](modules/05-advanced-rag/README.md) | Precision, recall, nDCG, failure buckets, a release gate; semantic ranker and agentic retrieval | Local + Free tier | 4 | Ready |
| 06 | [Tools and single agents](modules/06-tools-and-agents/README.md) | A technician agent that looks things up before it answers | Local | 5 | Ready |
| 07 | [Multi-agent and human approval](modules/07-multi-agent-and-approval/README.md) | A visit plan by three agents that waits for a person | Local | 6 | Ready |
| 08 | [MCP server and client, A2A](modules/08-mcp-and-a2a/README.md) | Tools behind the MCP standard, with a token check | Local | 7 | Ready |
| 09 | [Evaluation, content safety, red teaming](modules/09-evaluation-and-safety/README.md) | Three measurements for a release decision, and a shield | Local + Pay-as-you-go | 8 | Ready |
| 10 | [Observability and tracing](modules/10-observability/README.md) | Traces for each question, and an error budget | Local + Pay-as-you-go | 9 | Ready |
| 11 | Identity and security architecture | The `secure` profile, explained and extended | Secure | 9 | Planned |
| 12 | API Management AI gateway and cost control | Token limits, model routing, chargeback | Pay-as-you-go | 10 | Planned |
| 13 | LLMOps: CI/CD, evaluation gates, IaC | OIDC pipeline with an eval gate | Pay-as-you-go | 11 | Planned |
| 14 | Data for AI | Cosmos DB vector search and chat history | Free tier | 11 | Planned |
| 15 | [Architecture practice](modules/15-architecture-practice/README.md) | Well-Architected review, landing zone, HA/DR, ADRs; enterprise AI platform extension | Local | 11 | Planned (outline) |
| 16 | Bridge to low-code | Copilot Studio calls your MCP server and API | Needs licence | 12 | Planned |

The week column follows a 13-week program; work at your own pace.

**Three levels, one path.** The kit trains AI architects, senior AI architects and principal AI architects. Every challenge is tagged with the level it proves, and the capstone has a tier for each. See [docs/role-levels.md](docs/role-levels.md) and [docs/capstone.md](docs/capstone.md).

---

## Challenges: build a feature, send a pull request

Every module ends with challenges like these:

- **C04.2** Add a semantic ranker step and prove with the eval that it beats plain hybrid search.
- **C04.4** Make ingestion event-driven with Azure Functions and Event Grid.
- **C00.3** Add a scheduled GitHub Action that warns when a deployed environment is older than 24 hours.

Each one has a cost label, a difficulty, a level (Architect, Senior or Principal) and a measurable "done when". The full list is in [docs/challenges.md](docs/challenges.md). How to claim one and send a good pull request: [CONTRIBUTING.md](CONTRIBUTING.md).

---

## What is proven, and what is not yet

We only mark something verified when there is a run log. [docs/verification.md](docs/verification.md) lists what CI proves on every pull request, what was proven by a real Azure deployment and when, and what still needs a real test.

## Repository layout

```text
azure.yaml            azd entry point: services and hooks
infra/                Bicep: main.bicep + modules, one template for all profiles
src/fernhollow/       RAG library: config, models, chunking, retrieval, rag, ingest, evaluation
src/api/              FastAPI app, chat page, Dockerfile
src/dotnet/           the same library and API in C# (.NET 10), xUnit tests, Dockerfile
src/Dockerfile.api    Python or .NET image by API_STACK (prepared, not wired into azd yet)
data/docs/            synthetic Fernhollow documents
eval/                 golden question set and results
modules/              the course: one folder per module
docs/                 architecture, guides, costs, verification (published as a site)
scripts/              hooks, local run, checks
```

## Certification mapping

The modules line up with AI-103 (Azure AI Apps and Agents Developer Associate), AI-500 (Multi-Agent AI Solutions Expert), AZ-305 (Azure Solutions Architect Expert) and AB-100 (Agentic AI Business Solutions Architect). Each module lists its exam skills. AI-102 and AI-900 were retired on 30 June 2026. Sources: [docs/research-notes.md](docs/research-notes.md).

## Sister repo

`copilot-studio-architect-kit` covers the low-code track (Copilot Studio and Power Platform). Module 16 here connects the two.

## Responsible AI and disclaimers

- Fernhollow Wind Services is fictional. All data is synthetic. Any match with a real company is a coincidence.
- This is training material, not a production-certified product. AI answers can be wrong; the app shows its sources so people can check.
- Read [TRANSPARENCY_FAQ.md](TRANSPARENCY_FAQ.md) for intended use and limits, and [SECURITY.md](SECURITY.md) to report a problem.
- Prices and product facts were checked on 3 December 2026 and change often.

## License

[MIT](LICENSE). Community project, not affiliated with or endorsed by Microsoft. Microsoft, Azure and related names are trademarks of Microsoft.
