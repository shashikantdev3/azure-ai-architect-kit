# Research notes

Facts this kit is built on, checked on **3 December 2026**. Azure AI products, names, prices and limits change every few weeks, so each fact has a source link and the page date (the page's `ms.date`, or the release date for a package). If you find something out of date, please open an issue or a pull request.

Prices are USD list prices for East US 2 from the official [Azure Retail Prices API](https://prices.azure.com/api/retail/prices). We used the API because the azure.microsoft.com pricing pages showed placeholders instead of numbers when we checked. Monthly figures assume 730 hours. Always confirm with the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/) for your own region.

Anything we could not confirm is marked **NOT CONFIRMED** and listed again at the end.

---

## 1. Free vs paid: the honest summary

1. **You cannot run cloud models on a free account.** The Foundry model deployment guide asks for "an Azure subscription with a valid payment method" and tells people without one to create a paid account. So the kit's `free` profile deploys only free-tier Azure services, and the models run on your own machine (Foundry Local or Ollama).
2. **The Azure free account is $200 for 30 days.** After 30 days, or once the credit is spent, you must move to pay-as-you-go or the services are disabled. Free-tier services (for example AI Search Free, Functions free grant) stay free after you upgrade.
3. **Model quota has a "Free tier" (Tier 0)** that cannot ask for increases. No Microsoft page says a free trial lands in Tier 0, and community answers report 0 tokens per minute on trials. Treat trial model quota as "maybe none".
4. **The old cheap models are closed to new users.** gpt-4.1-mini and gpt-4o-mini are now "Deprecated", which means a subscription that never used them cannot deploy them. The kit defaults to **gpt-5.4-mini** (chat) and **text-embedding-3-small** (embeddings).
5. **A pay-as-you-go run of the core labs costs a few dollars**, mostly model tokens plus about $5 a month for a container registry, if you tear down after each session.
6. **Some topics have a real fixed cost.** The AI gateway lab uses API Management Basic v2 (about $150 a month, billed by the hour; the Consumption tier has no token-limit policy). The `secure` profile (private networking) costs about $120 a month before any usage, so deploy it, test it and tear it down the same day.
7. **GitHub Models is gone** (retired 30 July 2026). The only zero-cost model path is a local model.
8. **Region matters.** Use **East US** or **Sweden Central**. East US 2 cannot take new dedicated AI Search services right now.

---

## 2. Azure account, quota and models

| Fact | Source | Date |
|---|---|---|
| Free account: $200 credit for 30 days; then move to pay-as-you-go or services are disabled. 20+ services free for 12 months (new customers), 65+ always free. Needs a credit or debit card. | [Azure free account](https://azure.microsoft.com/pricing/purchase-options/azure-account) | no date shown |
| Deploying a Foundry model needs "an Azure subscription with a valid payment method". | [Deploy Foundry models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/deploy-foundry-models) | 2026-07-28, updated 2026-11-24 |
| Quota tiers: Free (Tier 0) and Tiers 1 to 6, based on usage, payment history and offer type. Tier 0 Global Standard: text-embedding-3-small 1M tokens per minute, gpt-5-mini 0. Tier 1: gpt-5-mini 1M, text-embedding-3-small 1M. | [Quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits) | 2026-08-20 |
| Tier 0 subscriptions cannot request quota increases. | [Manage quota](https://learn.microsoft.com/azure/foundry-classic/openai/how-to/quota) | 2026-05-04 |
| "Deprecated" (12 months after launch) blocks subscriptions that never used the model. Retirement comes at 18 months. | [Model lifecycle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements) | updated 2026-11-24 |
| Retirements: gpt-4.1-mini and gpt-4o-mini on 2027-04-14; gpt-5 and gpt-5-nano on 2027-02-09; o1, o3, o3-mini, o4-mini already retired on 2026-11-19. | [Retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) | 2026-11-18 |

**Model prices per 1M tokens (Global Standard, Retail Prices API, 3 Dec 2026)**

| Model | Input | Cached input | Output | Status / retires |
|---|---|---|---|---|
| gpt-5.4-mini | $0.75 | $0.075 | $4.50 | GA, retires 2027-09-21 (kit default) |
| gpt-5.4-nano | $0.20 | $0.02 | $1.25 | GA, retires 2027-09-21 (cheap option) |
| gpt-4.1-mini | $0.40 | $0.10 | $1.60 | Deprecated, retires 2027-04-14 |
| gpt-4o-mini (2024-07-18) | $0.15 | $0.075 | $0.60 | Deprecated, retires 2027-04-14 |
| text-embedding-3-small | $0.02 | n/a | n/a | retires 2028-02-09 (kit default) |
| gpt-5-mini | NOT CONFIRMED | | | retires 2027-07-13 |

Data Zone deployments cost about 10% more than Global.

---

## 3. Microsoft Foundry (formerly Azure AI Foundry)

| Fact | Source | Date |
|---|---|---|
| The product is **Microsoft Foundry** (Azure AI Studio, then Azure AI Foundry, then Microsoft Foundry). Azure AI Services are now **Foundry Tools**. Portals: Foundry (new) and Foundry (classic). | [What is Foundry](https://learn.microsoft.com/azure/foundry/what-is-foundry) | 2026-08-13 |
| Resource model: one **Foundry resource** (`Microsoft.CognitiveServices/accounts`) with child **projects**. Hub-based projects are classic only and get no new investment (no formal retirement date found). | [What is Foundry](https://learn.microsoft.com/azure/foundry/what-is-foundry), [GA status](https://learn.microsoft.com/azure/foundry/concepts/general-availability) | 2026-08-13, 2026-11-30 |
| New Foundry portal is GA. Monitoring, AI Gateway, Memory and agent guardrails are still preview. | [GA status](https://learn.microsoft.com/azure/foundry/concepts/general-availability) | 2026-11-30 |
| APIs moved to stable `/openai/v1/` routes (no monthly `api-version`) and to the **Responses API**. | [What is Foundry](https://learn.microsoft.com/azure/foundry/what-is-foundry) | 2026-08-13 |
| Python: `azure-ai-projects` 2.11.0 (stable, needs `openai>=3.0.0`). Call models with `AIProjectClient(...).get_openai_client()` and `DefaultAzureCredential`. For embeddings use the OpenAI SDK on `https://<resource>.openai.azure.com/openai/v1/` with a bearer token provider, because the project endpoint does not route embeddings yet. | [SDK overview](https://learn.microsoft.com/azure/foundry/how-to/develop/sdk-overview), [Quickstart](https://learn.microsoft.com/azure/foundry/quickstarts/get-started-code), [PyPI](https://pypi.org/project/azure-ai-projects/) | 2026-10-06, 2026-09-03, 2026-11-13 |
| `azure-ai-inference` is retired; move to the OpenAI SDK. Exact retirement date NOT CONFIRMED. | [Migration guide](https://learn.microsoft.com/azure/foundry/how-to/model-inference-to-openai-migration) | 2026-06-04 |
| RBAC renames: Azure AI User is now **Foundry User**; also **Foundry Owner**, **Foundry Account Owner**, **Foundry Project Manager**, and a new **Foundry Agent Consumer**. Role IDs did not change. Do not use "Azure AI Developer" for Foundry projects. | [Foundry RBAC](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) | 2026-11-18 |

Role IDs for Bicep (from the same page): Foundry User `53ca6127-db72-4b80-b1b0-d745d6d5456d`, Foundry Project Manager `eadc314b-1a2d-4efa-be10-5d325db5065e`, Foundry Agent Consumer `eed3b665-ab3a-47b6-8f48-c9382fb1dad6`.

---

## 4. Agents, MCP and A2A

| Fact | Source | Date |
|---|---|---|
| **Foundry Agent Service** core is GA. Agent types: prompt agents, voice prompt agents, and hosted agents (your own code in a container, for example Agent Framework or LangGraph). | [Agents overview](https://learn.microsoft.com/azure/foundry/agents/overview) | 2026-10-26 |
| **Foundry Workflows** (preview) were retired on 1 Dec 2026; use Microsoft Agent Framework instead. **Toolboxes** (tools behind one managed MCP endpoint) are GA. | [GA status](https://learn.microsoft.com/azure/foundry/concepts/general-availability) | 2026-11-30 |
| Agent Service **MCP tool**: remote MCP servers only, public or private (private needs a VNet, for example Container Apps with internal ingress). Supports `require_approval` and Entra, key, OAuth passthrough or no auth. | [MCP tool](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/model-context-protocol) | 2026-11-17 |
| Agent Service supports **A2A v1.0** (GA); v0.3 is preview. | [Agents overview](https://learn.microsoft.com/azure/foundry/agents/overview) | 2026-10-26 |
| **Microsoft Agent Framework** 1.0 GA on 3 Apr 2026. Python package `agent-framework` 1.26.0. Direct successor to Semantic Kernel and AutoGen. Has workflows, human-in-the-loop, MCP clients, OpenTelemetry, and orchestrations (sequential, concurrent, group chat, handoff, magentic). | [Release blog](https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-version-1-0/), [Overview](https://learn.microsoft.com/agent-framework/overview/), [PyPI](https://pypi.org/project/agent-framework/) | 2026-04-03, 2026-10-23, 2026-11-12 |
| .NET packages: `Microsoft.Agents.AI` 1.28.0 is stable on NuGet; the overview's .NET install line for `Microsoft.Agents.AI.Foundry` uses `--prerelease`. `Microsoft.SemanticKernel` 1.82.0 is still released. The kit's .NET choice: [ADR 0010](architecture/adr/0010-agents-in-dotnet-with-agent-framework.md). | [Overview](https://learn.microsoft.com/agent-framework/overview/agent-framework-overview), [NuGet](https://www.nuget.org/packages/Microsoft.Agents.AI) | 2026-10-23, checked 2026-12-04 |
| **Semantic Kernel** gets critical fixes; most new features go to Agent Framework. | [SK and Agent Framework](https://devblogs.microsoft.com/semantic-kernel/semantic-kernel-and-microsoft-agent-framework/) | no date shown |
| **LangGraph** `langgraph` 1.2.25; works with Foundry through `langchain-openai` or `langchain-azure-ai`. | [PyPI](https://pypi.org/project/langgraph/) | 2026-12-01 |
| **MCP spec** latest is **2026-07-28**: stateless requests, no `initialize` handshake (with a fallback for old clients). Transports: stdio and Streamable HTTP (HTTP+SSE is no longer standard). | [MCP spec](https://modelcontextprotocol.io/specification/latest) | 2026-07-28 |
| MCP Python SDK `mcp` 2.3.0. In v2, **FastMCP was renamed `MCPServer`** (`from mcp.server import MCPServer`). | [PyPI](https://pypi.org/project/mcp/), [v2 migration](https://py.sdk.modelcontextprotocol.io/v2/migration/) | 2026-10-02 |
| Azure Functions has an **MCP extension** (tool, resource, prompt triggers; endpoint `/runtime/webhooks/mcp`). GA or preview NOT CONFIRMED. | [Functions MCP bindings](https://learn.microsoft.com/azure/azure-functions/functions-bindings-mcp) | 2026-08-25 |
| API Management can **expose a REST API as an MCP server** (tools only) on Developer, Basic, Basic v2, Standard, Standard v2, Premium, Premium v2. Not on Consumption. | [Expose REST as MCP](https://learn.microsoft.com/azure/api-management/export-rest-mcp-server) | 2026-04-28 |
| **Copilot Studio** can use MCP servers: tools and resources, generative orchestration must be on. Streamable HTTP only. Sign-in: none, API key or OAuth 2.0. More facts, with dates, in [module 16](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/16-bridge-to-low-code/six-things.md). | [Copilot Studio MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp), [Connect a server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-existing-server-to-agent) | 2026-11-19, 2026-11-18 |
| **Copilot Credits**: 0.01 USD each with pay-as-you-go. Generative answer 2, agent action 5. A reasoning model adds 10 credits per 1,000 tokens. | [Meters](https://learn.microsoft.com/power-platform/admin/pay-as-you-go-meters), [Rates](https://learn.microsoft.com/microsoft-copilot-studio/requirements-messages-management) | 2026-10-14, 2026-11-24 |
| **A2A** spec v1.0 under the Linux Foundation. Python SDK `a2a-sdk` 1.4.0. | [A2A](https://a2a-protocol.org/latest/), [PyPI](https://pypi.org/project/a2a-sdk/) | 2026-11-30 |

---

## 5. Search and data

| Fact | Source | Date |
|---|---|---|
| "Azure AI Search is now **Foundry IQ**". Docs title: Foundry IQ (Azure AI Search). Knowledge bases group knowledge sources; **agentic retrieval** plans subqueries, runs them in parallel, reranks and returns citations. API GA, portal preview. | [What is Foundry IQ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq) | 2026-11-04 |
| **Free tier**: one per subscription, 50 MB, 3 indexes, 3 indexers, 3 skillsets, 3 knowledge bases; indexer runs 1 to 3 minutes; may be deleted after long inactivity. | [Limits](https://learn.microsoft.com/azure/search/search-limits-quotas-capacity) | 2026-11-24 |
| Free tier has **no** private endpoint, IP firewall, managed identity, customer-managed keys or availability zones. | [Tiers](https://learn.microsoft.com/azure/search/search-sku-tier) | 2026-11-24 |
| **Basic**: about $73.73 a month ($0.101 per hour); 15 GB per partition, 15 indexes, private endpoints supported. Semantic ranker: first 1,000 queries a month free, then $1 per 1,000. Agentic retrieval: first 50M tokens a month free, then $0.022 per 1M. A **Serverless** tier is new (billing from 2026). | [Limits](https://learn.microsoft.com/azure/search/search-limits-quotas-capacity), [Pricing](https://azure.microsoft.com/pricing/details/search/), Retail API | 2026-11-24 |
| **Conflict:** the pricing page says semantic ranker is not on the Free tier; the tier and region docs (updated late Nov 2026) say it runs on Free. The kit treats it as "may work on Free; test it". | [Tiers](https://learn.microsoft.com/azure/search/search-sku-tier), [Pricing](https://azure.microsoft.com/pricing/details/search/) | 2026-11-24 |
| **Regions**: East US and Sweden Central have semantic ranker, agentic retrieval, Serverless, and Global Standard gpt-5.4-mini and text-embedding-3-small. **East US 2, West Europe, North Europe, Germany West Central cannot take new dedicated search services** (high demand). | [Search regions](https://learn.microsoft.com/azure/search/search-region-support), [Model regions](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) | 2026-11-25, 2026-09-03 |
| Python `azure-search-documents` 12.1.0. | [Search overview](https://learn.microsoft.com/azure/search/search-what-is-azure-search) | 2026-11-09 |
| **Cosmos DB free tier**: 1,000 RU/s and 25 GB for the life of the account, one per subscription, not for serverless. Vector search is not supported with shared (database-level) throughput, so give the container its own throughput. | [Free tier](https://learn.microsoft.com/azure/cosmos-db/free-tier), [Vector search](https://learn.microsoft.com/azure/cosmos-db/vector-search) | updated 2026-04-27, 2026-11-17 |
| Vector algorithms: exhaustive KNN (exact, no vector quota) and HNSW (approximate, in memory, uses quota). HNSW `efConstruction` default 400 (100 to 1,000). Metrics: cosine, dotProduct, euclidean; use cosine for Azure OpenAI embeddings. Same embedding model for indexing and querying. | [Vector search overview](https://learn.microsoft.com/azure/search/vector-search-overview), [Vector ranking](https://learn.microsoft.com/azure/search/vector-search-ranking) | 2026-08-05, 2026-01-21 |
| Hybrid ranking: RRF with k around 60; top 50 keyword matches plus top k vector matches; `maxTextRecallSize` default 1,000. With cosine, `@search.score` is 1 / (1 + cosine distance). Semantic `@search.rerankerScore` runs 0 to 4. | [Hybrid ranking](https://learn.microsoft.com/azure/search/hybrid-search-ranking) | 2026-11-09 |
| Vector index size = documents x dimensions x bytes per value, plus 1% to 20% HNSW overhead and deleted documents; quota per partition; disk about three times memory. Example: 1,000 x 1,536 float32 = 6,144,000 bytes. | [Vector index size](https://learn.microsoft.com/azure/search/vector-search-index-size) | 2026-11-09 |
| Compression: scalar (int8) and binary quantisation with rescoring and oversampling, `truncateDimension` for text-embedding-3, narrow types (`Edm.Half`), `stored: false` (up to 50% less disk). Latest stable REST API: **2026-10-01** (the kit still defaults to 2024-07-01, see challenge C03.6). | [Compression and storage](https://learn.microsoft.com/azure/search/vector-search-how-to-configure-compression-storage) | 2026-11-09 |
| `vectorFilterMode`: `preFilter` (default for indexes created after about October 2023, recommended), `postFilter`, `strictPostFilter` (preview). | [Vector filters](https://learn.microsoft.com/azure/search/vector-search-filters) | 2026-04-27 |
| text-embedding-3-small 1,536 and text-embedding-3-large 3,072 dimensions, both shortenable with `dimensions`; 8,192 input tokens. Per request: at most 2,048 inputs and 300,000 tokens. | [Foundry models](https://learn.microsoft.com/azure/ai-foundry/openai/concepts/models), [Embeddings how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/embeddings) | 2026-09-21, 2026-07-22 |
| Semantic ranker reranks the top 50 results; `@search.rerankerScore` 0 to 4; reads up to about 2,000 tokens per document; one title field, content and keyword fields in priority order; billed only when `queryType=semantic` with non-empty search text. Generative query rewrite (up to 10 variants) is **public preview** and can drop exact identifiers. Scoring profiles work with keyword, vector, hybrid and semantic. | [Semantic ranking](https://learn.microsoft.com/azure/search/semantic-search-overview), [Configure](https://learn.microsoft.com/azure/search/semantic-how-to-configure), [Query rewrite](https://learn.microsoft.com/azure/search/semantic-how-to-query-rewrite), [Scoring profiles](https://learn.microsoft.com/azure/search/index-add-scoring-profiles) | 2026-08-05, 2026-11-09, 2026-11-09, 2026-11-09 |
| Agentic retrieval: GA contract in REST `2026-10-01` with reasoning effort minimal, low, medium; newer features in `2026-11-01-preview`. Knowledge base over knowledge sources; planning tokens billed on the model deployment, retrieval tokens on the search service. Adds latency compared with a single query. | [Agentic retrieval](https://learn.microsoft.com/azure/search/agentic-retrieval-overview) | 2026-11-23 |

---

## 6. Compute, safety, monitoring and other services

| Service | Free grant or price | Source | Date |
|---|---|---|---|
| Functions Flex Consumption | 250,000 executions and 100,000 GB-s free a month; then $0.40 per 1M and $0.000026 per GB-s. "Always ready" has no free grant. | [Flex Consumption](https://learn.microsoft.com/azure/azure-functions/flex-consumption-plan), Retail API | 2026-11-17 |
| Functions Consumption | 1M executions and 400,000 GB-s free a month. | Retail API | 2026-12-03 |
| Container Apps (Consumption) | 180,000 vCPU-s, 360,000 GiB-s, 2M requests free per subscription a month. Private endpoints add a management charge (about $0.10 per hour). | [Billing](https://learn.microsoft.com/azure/container-apps/billing), Retail API | updated 2026-03-25 |
| Container Registry Basic | About $5 a month ($0.1666 a day). No free tier. | Retail API | 2026-12-03 |
| Content Safety F0 | 5,000 text records and 5,000 images a month, 5 requests per second. S0 $0.375 per 1,000 text records. | [Overview](https://learn.microsoft.com/azure/ai-services/content-safety/overview) | 2026-11-06 |
| Prompt Shields | User prompt attack detection on by default in Foundry guardrails; document attack detection off by default. Agent guardrails preview. | [Prompt Shields](https://learn.microsoft.com/azure/ai-services/content-safety/concepts/jailbreak-detection) | 2026-08-28 |
| Document Intelligence F0 | 500 pages a month, only the first 2 pages of each request, 4 MB max. | [Limits](https://learn.microsoft.com/azure/ai-services/document-intelligence/service-limits) | 2026-09-08 |
| Log Analytics / Application Insights | First 5 GB a month free (from the price list), then $2.30 per GB in East US ($2.76 in East US 2); 31 days retention included. | [Log costs](https://learn.microsoft.com/azure/azure-monitor/logs/cost-logs), Retail API | 2026-09-02 |
| Key Vault Standard | $0.03 per 10,000 operations. | Retail API | 2026-12-03 |
| Blob Storage Hot LRS | $0.0184 per GB a month. | Retail API | 2026-12-03 |
| API Management | No free tier. Consumption: 1M calls free, then $0.035 per 10,000. Developer about $48 a month (no SLA). Basic v2 about $150. Standard v2 about $700. Premium v2 about $2,800. | Retail API | 2026-12-03 |
| APIM AI gateway policies | `llm-token-limit` works on Developer, Basic, Basic v2, Standard, Standard v2, Premium, Premium v2, **not Consumption**. Semantic cache lookup works on all tiers but needs an external cache. | [Token limit](https://learn.microsoft.com/azure/api-management/llm-token-limit-policy), [Semantic cache](https://learn.microsoft.com/azure/api-management/llm-semantic-cache-lookup-policy) | 2026-04-01, 2026-08-18 |
| APIM networking | Inbound private endpoint: Developer, Basic, Standard, Standard v2, Premium, Premium v2. Outbound VNet integration: Standard v2 and Premium v2. | [APIM networking](https://learn.microsoft.com/azure/api-management/virtual-network-concepts) | updated 2026-06-26 |
| Private endpoint | $0.01 per hour each (about $7.30 a month) plus $0.01 per GB each way. | Retail API | 2026-12-03 |
| Azure Bastion | Basic about $139 a month. The kit avoids Bastion. | Retail API | 2026-12-03 |
| Budgets | `Microsoft.Consumption/budgets` can be deployed with Bicep at resource group scope, with action groups. Not supported on Sponsorship or Azure for Students subscriptions. New subscriptions can take up to 48 hours before budgets work. | [Budget template](https://learn.microsoft.com/azure/templates/microsoft.consumption/budgets), [Cost data rules](https://learn.microsoft.com/azure/cost-management-billing/costs/understand-cost-mgt-data) | updated 2026-09-21, 2026-06-02 |

---

## 7. Evaluation, red teaming and tracing

| Fact | Source | Date |
|---|---|---|
| Foundry evaluations are GA. Groundedness, Relevance, Retrieval, Tool Call Accuracy and the safety evaluators have no preview label; Task Adherence, Intent Resolution, Task Completion and Groundedness Pro are preview. | [Built-in evaluators](https://learn.microsoft.com/azure/foundry/concepts/built-in-evaluators) | 2026-09-09 |
| `azure-ai-evaluation` 1.18.12 is stable. | [PyPI](https://pypi.org/project/azure-ai-evaluation/) | 2026-11-12 |
| Red teaming is GA in the new portal. The local SDK (`azure-ai-evaluation[redteam]`, built on PyRIT) is preview and not compatible with the new Foundry SDK. | [AI Red Teaming Agent](https://learn.microsoft.com/azure/foundry/how-to/develop/run-scans-ai-red-teaming-agent) | 2026-04-10 |
| Tracing uses OpenTelemetry and stores data in Application Insights. GA for prompt, hosted and external agents. Follows the OpenTelemetry GenAI semantic conventions (status "Development"). Exporter: `azure-monitor-opentelemetry` 1.8.12. | [Agent tracing](https://learn.microsoft.com/azure/foundry/observability/concepts/trace-agent-concept) | 2026-08-28 |

---

## 8. Local models (no Azure)

| Fact | Source | Date |
|---|---|---|
| **Foundry Local** runs models on your device (Windows, macOS on Apple silicon, Linux), no Azure subscription needed. OpenAI-compatible API. Not designed for multi-user serving. | [What is Foundry Local](https://learn.microsoft.com/azure/foundry-local/what-is-foundry-local) | 2026-10-22 |
| Install: `winget install Microsoft.FoundryLocal` or `brew tap microsoft/foundrylocal && brew install foundrylocal`. `foundry server start --port N` serves `http://localhost:N/v1`. No Linux CLI install documented. | [CLI reference](https://learn.microsoft.com/azure/foundry-local/reference/reference-cli) | 2026-08-13 |
| Embeddings work through the SDK (`qwen3-embedding-0.6b`). A `/v1/embeddings` REST route and any Docker image are NOT CONFIRMED. | [Embeddings](https://learn.microsoft.com/azure/foundry-local/how-to/how-to-generate-embeddings) | 2026-10-22 |
| **Ollama** (`ollama/ollama` image) is OpenAI-compatible at `http://localhost:11434/v1` with chat completions, tools, embeddings and models. The kit's docker compose path uses Ollama for this reason. | [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility) | 2026-12 |
| **GitHub Models** was fully retired on 30 July 2026. | [About GitHub Models](https://docs.github.com/en/github-models/about-github-models) | no date shown |

---

## 9. Azure Developer CLI (azd) and Bicep

| Fact | Source | Date |
|---|---|---|
| Latest azd is **1.40.0** (25 Nov 2026). Install: `winget install microsoft.azd`, `brew install azure/azd/azd`, or the Linux steps on the install page. | [Install azd](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd), [Releases](https://github.com/Azure/azure-dev/releases) | 2026-07-27 (updated 2026-12-02) |
| `azure.yaml` supports `services` (host `containerapp`, `function` and more), `hooks` (preprovision, postprovision, predown, postdown and more, with `windows`/`posix` blocks), `requiredVersions`, and `infra.layers`. | [azure.yaml schema](https://learn.microsoft.com/azure/developer/azure-developer-cli/azd-schema) | 2026-11-19 |
| Values flow from `azd env set` into `infra/main.parameters.json` (`${AZURE_ENV_NAME}`, `${AZURE_LOCATION}`); Bicep outputs are written back to `.azure/<env>/.env`. The `${VAR=default}` form works (azd uses the envsubst library) but is not documented on Learn. | [Environment variables](https://learn.microsoft.com/azure/developer/azure-developer-cli/manage-environment-variables) | updated 2026-10-16 |
| `azd down --force --purge` permanently deletes soft-deleted resources. In the azd source this covers Key Vault and App Configuration (when purge protection is off), API Management, Foundry / AI Services accounts, and Log Analytics workspaces. It does **not** cover anything with purge protection on, Entra app registrations, or subscription-scope role assignments. | [azd reference](https://learn.microsoft.com/azure/developer/azure-developer-cli/reference), [azd source](https://github.com/Azure/azure-dev) | 2026-11-18 |
| In `azure.yaml`, Learn lists environment substitution for `image`, `registry` and `tag`, not for `project`, `docker.path` or `docker.buildArgs`. The azd source does substitute `docker.buildArgs` (`resolveDockerBuildArgs`), which the planned `API_STACK` switch will rely on (not wired yet); not yet proven in a real deploy. | [azure.yaml schema](https://learn.microsoft.com/azure/developer/azure-developer-cli/azd-schema), [azd source](https://github.com/Azure/azure-dev) | 2026-11-19, checked 2026-12-04 |
| `azd provision --preview` shows planned changes. `azd pipeline config` sets up GitHub Actions with federated (OIDC) credentials. | [Pipeline config](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline) | 2026-06-12 |
| Bicep CLI 0.49.2: `bicep build`, `bicep lint` (exits 1 on errors, SARIF output). Linter rules live in `bicepconfig.json`. | [Bicep CLI](https://learn.microsoft.com/azure/azure-resource-manager/bicep/bicep-cli), [Linter](https://learn.microsoft.com/azure/azure-resource-manager/bicep/linter) | 2026-11-30, 2026-10-29 |
| **Azure Verified Modules**: `br/public:avm/res/<provider>/<resource>:<version>`. The public Bicep registry now holds AVM modules only. | [AVM Bicep index](https://azure.github.io/Azure-Verified-Modules/indexes/bicep/bicep-resource-modules/) | 2026-12-03 |

---

## 9a. .NET

| Fact | Source | Date |
|---|---|---|
| **.NET 10 is the LTS** (support ends 2028-11-14). .NET 11 is STS (released 2026-11-10). .NET 8 and 9 are out of support. Install on Windows: `winget install Microsoft.DotNet.SDK.10`. | [Support policy](https://dotnet.microsoft.com/platform/support/policy/dotnet-core), [Install on Windows](https://learn.microsoft.com/dotnet/core/install/windows) | 2026-11-10, 2026-11-11 |
| Azure OpenAI **v1 API from C#**: the `OpenAI` package with `BearerTokenPolicy(new DefaultAzureCredential(), "https://ai.azure.com/.default")` and the endpoint `https://<resource>.openai.azure.com/openai/v1/`. The token-policy constructor needs `#pragma warning disable OPENAI001`. No separate Azure OpenAI client is needed. | [API version lifecycle](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle), [Supported languages](https://learn.microsoft.com/azure/foundry/openai/supported-languages) | 2026-05-13, 2026-07-20 |
| **Microsoft.Extensions.AI**: `IChatClient` and `IEmbeddingGenerator` in `Microsoft.Extensions.AI.Abstractions`; most apps reference `Microsoft.Extensions.AI`. `Microsoft.Extensions.AI.OpenAI` 11.0.1 adds `AsIChatClient()` and `AsIEmbeddingGenerator()`. | [Microsoft.Extensions.AI](https://learn.microsoft.com/dotnet/ai/microsoft-extensions-ai), [NuGet](https://www.nuget.org/packages/Microsoft.Extensions.AI.OpenAI) | 2026-09-14, checked 2026-12-04 |
| NuGet versions used: Azure.Identity 1.21.0, Azure.Search.Documents 12.1.0, OpenAI 2.15.0, Microsoft.Extensions.AI 11.0.1, xunit.v3 4.0.3, Microsoft.AspNetCore.Mvc.Testing 10.0.15, Azure.Monitor.OpenTelemetry.AspNetCore 1.6.0. Latest stable `Azure.AI.OpenAI` is 2.1.0 (Dec 2024). | [nuget.org](https://www.nuget.org/) | checked 2026-12-04 |
| On the .NET 10 SDK, `dotnet test` with xUnit v3 needs Microsoft.Testing.Platform turned on in `global.json` (`"test": {"runner": "Microsoft.Testing.Platform"}`); the old VSTest route stops with an error. | Seen in a local build, SDK 10.0.404; error links to [aka.ms/dotnet-test-mtp-error](https://aka.ms/dotnet-test-mtp-error) | 2026-12-04 |

---

## 10. Certifications

| Credential | Status | Source |
|---|---|---|
| **AI-103** Developing AI Apps and Agents on Azure, leads to Azure AI Apps and Agents Developer Associate | Live | [Certification page](https://learn.microsoft.com/credentials/certifications/azure-ai-apps-and-agents-developer-associate/) (updated 2026-12-02) |
| **AI-500** Designing and Implementing Multi-Agent AI Solutions, leads to Multi-Agent AI Solutions Expert | Live | [Exam page](https://learn.microsoft.com/credentials/certifications/exams/ai-500/) |
| **AZ-305** Designing Microsoft Azure Infrastructure Solutions, leads to Azure Solutions Architect Expert (needs AZ-104) | Live | [Learn credentials](https://learn.microsoft.com/credentials/) |
| **AB-100** Agentic AI Business Solutions Architect | Live | [Exam page](https://learn.microsoft.com/credentials/certifications/exams/ab-100/) |
| **AB-620** AI Agent Builder Associate (Copilot Studio) | Live; exam URL returned 404 when checked | [Certification page](https://learn.microsoft.com/credentials/certifications/ai-agent-builder-associate/) |
| **AI-102** and **AI-900** | Retired 30 Jun 2026 (AI-900 replaced by AI-901) | [Retired exams](https://learn.microsoft.com/credentials/retired-certification-exams) |

Applied Skills that match kit modules: Integrate MCP tools with agents in Microsoft Foundry; Get started developing agents in Microsoft Foundry; Develop an agent with integrated tools; Develop a generative AI chat app using the Microsoft Foundry SDK; Implement knowledge mining with Azure AI Search; Secure AI solutions in the cloud.

---

## 11. How the reference repos shaped this kit

We studied the structure (not the content or code) of two Microsoft solution accelerators and two community courses. What we took as ideas:

- **Accelerators** ([content processing](https://github.com/microsoft/content-processing-solution-accelerator), [multi-agent automation](https://github.com/microsoft/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator)): a README order of overview, quick deploy, prerequisites and costs, resources table, docs, Responsible AI FAQ, disclaimers; a numbered deployment guide; a quota check script; feature flags (private networking, monitoring, redundancy) that switch a sandbox deployment into a production-style one; Azure Verified Modules.
- **Courses** ([production agentic RAG](https://github.com/jamwithai/production-agentic-rag-course), [beginner local RAG](https://github.com/jamwithai/beginner-local-rag-system)): a "what you'll build" section, an architecture picture that grows week by week, a git tag per week so learners can compare, docker compose with a Makefile for local work, health checks to confirm progress.
- **Our own addition:** every module ends with open-ended challenges that learners build in their fork and send back as pull requests.

---

## 12. NOT CONFIRMED

1. Whether a free trial subscription lands in quota Tier 0 (community reports say trials often get 0 tokens per minute).
2. The exact per-service amounts on the "always free" list (the page did not load fully).
3. gpt-5-mini standard Global price.
4. Semantic ranker on the AI Search Free tier (docs and pricing page disagree).
5. Whether the East US 2 block on new dedicated search services also applies to the Free tier.
6. Whether Foundry Local's REST server exposes `/v1/embeddings`, and any official Docker image or Linux CLI.
7. ~~Whether Agent Service has any fee beyond model, tool and compute use.~~ Answered 2026-12-25: no extra charge for prompt agents. Hosted agents pay for compute time.
8. GA vs preview status of the Azure Functions MCP extension. Still open on 2026-12-25: the package is stable and has no preview label, but no page says GA.
9. ~~The exact retirement date of `azure-ai-inference`.~~ Answered 2026-12-25: 26 August 2026 ([move from classic](https://learn.microsoft.com/azure/foundry/how-to/navigate-from-classic)).
10. Whether the Log Analytics 5 GB free allowance is per workspace or per billing account.
11. ~~Whether the Container Apps $0.10 per hour management charge applies to Consumption environments without private endpoints.~~ Answered 2026-12-25: it does not. A Dedicated profile, a private endpoint on the environment, or planned maintenance starts it ([billing page](https://learn.microsoft.com/azure/container-apps/billing)).
12. ~~Official confirmation of A2A support inside Microsoft Agent Framework.~~ Answered 2026-12-25: yes, both ways, through the beta package `agent-framework-a2a`.
13. ~~Which SDK runs cloud evaluations in the new Foundry.~~ Answered 2026-12-25: `azure-ai-projects` 2.2.0 or later ([cloud evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation)).
14. Which MCP protocol version Copilot Studio uses. Microsoft's pages name the transport, not the version (read 2026-12-25). A [public report](https://github.com/XukuLLC/attesto_mcp_server/issues/6) of 2026-12-01 shows `initialize` with `2024-11-05`, and that an answer with `2025-11-25` is accepted. Task 16.6 would confirm it.
15. Whether a Copilot Studio agent can reach an MCP server on a private network. The [network page](https://learn.microsoft.com/microsoft-copilot-studio/admin-network-isolation-vnet) (2026-04-29) does not mention MCP servers. For A2A agents, which use the same connectors, Microsoft [says yes](https://learn.microsoft.com/microsoft-copilot-studio/add-agent-agent-to-agent) (2026-08-26). A [public lab](https://github.com/asevillano/mcp-private-lab) of November 2026 reports it for MCP.
16. How long the standard harness of Copilot Studio waits for a tool. 120 seconds is documented for the Microsoft Copilot harness only.
