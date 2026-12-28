# Old and new names

Microsoft renames its services often. This page lists every service that the kit uses or explains, with the old name, the new one and what really changed. Checked on **2026-12-25** against the linked official pages.

**Read this first.** Three different things get mixed up:

| Kind | What it means | What you do |
|---|---|---|
| **Renamed** | The same service with a new label | Nothing |
| **Replaced** | A different product takes over | Migrate your code or data |
| **Retired** | The old one is switched off on a date | Leave before that date |

**A rule that helps:** the label changes often. The technical name almost never does. That is why you will meet `Microsoft.CognitiveServices` and "OpenAI User" for years, although no page uses these brands any more.

## Services that this kit uses

| Old name | Name today | What happened, when | What else changed | Old name still visible | Source |
|---|---|---|---|---|---|
| Azure AI Studio, then Azure AI Foundry | **Microsoft Foundry** | Renamed Nov 2024, again Nov 2025 | A new portal beside "Foundry (classic)", at the same address, `ai.azure.com` | Resource type `Microsoft.CognitiveServices/accounts` | [Move from classic](https://learn.microsoft.com/azure/foundry/how-to/navigate-from-classic) (2026-12-16) |
| Azure OpenAI Service | **Azure OpenAI in Microsoft Foundry Models** | Renamed, no official date found | One address for all models, `/openai/v1`. An Azure OpenAI resource can be upgraded and keeps its address | Price page, `*.openai.azure.com`, role "Cognitive Services OpenAI User" | [Upgrade](https://learn.microsoft.com/azure/foundry/how-to/upgrade-azure-openai) (2026-12-16) |
| Azure AI hub and hub project | **Foundry project** | Replaced, from June 2025 | Another resource type. Hubs work only in the classic portal | Classic portal | [Resource types](https://learn.microsoft.com/azure/foundry-classic/concepts/resource-types) (2026-12-16) |
| Azure Search, Azure Cognitive Search, Azure AI Search | **Foundry IQ (Azure AI Search)** | Renamed Nov 2023, again Nov 2026 | Nothing technical. See the note below | Almost everywhere: `Microsoft.Search`, `*.search.windows.net`, roles, bills | [What's new](https://learn.microsoft.com/azure/search/whats-new) (2026-12-18) |
| Azure AI Agent Service | **Foundry Agent Service** | Renamed in 2025 | The version of March 2026 has another API: agents have versions | Classic docs | [Announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/building-production-ready-secure-observable-ai-agents-with-real-time-voice-with-/4501074) |
| Azure AI User, Azure AI Owner (roles) | **Foundry User, Foundry Owner** | Renamed in 2026, no official date found | Only the name. The role IDs are the same, so use IDs in code | Some portal pages | [Roles in Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) (2026-12-16) |
| Content filters | **Guardrails** | Renamed Nov 2025 | Now also for agents, not only for models | Foundry overview pages | [Foundry news](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-oct-nov-2025/) (2025-12-19) |
| Azure Active Directory (Azure AD) | **Microsoft Entra ID** | Renamed July to Dec 2023 | Only the name. Active Directory on Windows Server keeps its name | `az ad`, "AAD" in code | [New name](https://learn.microsoft.com/entra/fundamentals/new-name) (2026-12-08) |
| Managed Service Identity (MSI) | **Managed identity** | Renamed, no official date found | Only the name | "MSI" in older code | [Managed identity](https://learn.microsoft.com/azure/service-fabric/concepts-managed-identity) (2026-11-20) |
| Classic Application Insights | **Application Insights** in a Log Analytics workspace | Classic retired 29 Feb 2024 | Data is in the workspace, tables have new names | Old queries | [Create a resource](https://learn.microsoft.com/azure/azure-monitor/app/create-workspace-resource) (2026-10-09) |
| Azure DocumentDB (until 2017) | **Azure Cosmos DB** | Renamed May 2017 | More data models. "Azure DocumentDB" is now the name of another product, see below | `Microsoft.DocumentDB` | [Announcement](https://azure.microsoft.com/blog/dear-documentdb-customers-welcome-to-azure-cosmos-db/) (2017-05-17) |
| Azure Container Registry, Container Apps, API Management, Key Vault | No change | | | | |

**Is it "Azure AI Search" or "Foundry IQ"?** Both, for now. The service is renamed, the resource is not. Microsoft shows "Foundry IQ (Azure AI Search)". One trap: from November 2025 to November 2026, "Foundry IQ" meant only a new knowledge layer *on top of* Azure AI Search. Texts from that year use the narrow meaning. This kit says "Azure AI Search", because code, roles and bills still do.

## Services that this kit explains

| Old name | Name today | What happened, when | What to know | Source |
|---|---|---|---|---|
| Cognitive Services, then Azure AI services | **Foundry Tools** | Renamed July 2023, again Nov 2025 | The family of ready-made AI: speech, language, documents | [Foundry Tools](https://learn.microsoft.com/azure/ai-services/what-are-ai-services) (2026-12-16) |
| Form Recognizer | **Azure Document Intelligence** | Renamed July 2023 | Use API v4.0. Version 2.1 ends 15 Sep 2027 | [What's new](https://learn.microsoft.com/azure/ai-services/document-intelligence/whats-new) (2026-12-11) |
| Text Analytics, LUIS, QnA Maker | **Azure Language** | Replaced. QnA Maker retired 31 Oct 2025, LUIS 31 Mar 2026 | Content must be moved | [Migrate](https://learn.microsoft.com/azure/ai-services/language-service/reference/migrate) (2026-12-16) |
| Content Moderator | **Azure AI Content Safety** | Replaced. The old one retires 15 Mar 2027 | Another API. "Jailbreak detection" is now "Prompt Shields" | [Content Safety](https://learn.microsoft.com/azure/ai-services/content-safety/overview) (2026-12-14) |
| Bing Search APIs | **Grounding with Bing Search** | Replaced. The APIs retired 11 Aug 2025 | A tool for agents. Your question leaves the Azure boundary | [Bing tools](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/bing-tools) (2026-12-17) |
| Assistants API | **Responses API** and Foundry Agent Service | Replaced. Retired 26 Aug 2026 | Threads are now conversations | [Move from classic](https://learn.microsoft.com/azure/foundry/how-to/navigate-from-classic) (2026-12-16) |
| Azure AI Inference SDK | The `openai` package | Retired 26 Aug 2026 | Still on PyPI, without a warning | [Migration](https://learn.microsoft.com/azure/foundry/how-to/model-inference-to-openai-migration) (2026-10-19) |
| Prompt flow | **Microsoft Agent Framework** | Retires 20 Apr 2027 | Its images already get no security updates | [Prompt flow](https://learn.microsoft.com/azure/foundry-classic/concepts/prompt-flow) (2026-12-16) |
| Semantic Kernel, AutoGen | **Microsoft Agent Framework** | Replaced. Version 1.0 on 3 Apr 2026 | A new library: code must be migrated | [Announcement](https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-version-1-0/) |
| `FastMCP` in the MCP Python SDK | **`MCPServer`** | Renamed in version 2, 28 Jul 2026 | Old imports fail. FastMCP also lives on as a separate project | [Migration](https://py.sdk.modelcontextprotocol.io/v2/migration/) |
| Bot Framework SDK | **Microsoft 365 Agents SDK** | Replaced. Support ended 31 Dec 2025 | Not the same as Agent Framework | [Migration](https://learn.microsoft.com/microsoft-365/agents-sdk/bf-migration-guidance) (2026-10-16) |
| Power Virtual Agents | **Microsoft Copilot Studio** | Renamed 15 Nov 2023 | A wider product; old bots were kept | [Announcement](https://www.microsoft.com/en-us/microsoft-copilot/blog/copilot-studio/microsoft-power-virtual-agents-now-part-of-microsoft-copilot-studio/) |
| Messages (Copilot Studio billing) | **Copilot Credits** | Renamed 1 Sep 2025 | Packs and price stayed the same | [Licences](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing) (2026-12-04) |
| Azure Security Center, Azure Defender | **Microsoft Defender for Cloud** | Renamed Nov 2021 | One product instead of two | [Announcement](https://techcommunity.microsoft.com/blog/microsoftdefendercloudblog/a-new-name-for-multi-cloud-security-microsoft-defender-for-cloud/2943020) |
| Azure Front Door (classic), Azure CDN (classic) | **Azure Front Door** Standard and Premium | Retire 31 Mar 2027 and 30 Sep 2027 | Another resource type | [Questions and answers](https://learn.microsoft.com/azure/frontdoor/classic-retirement-faq) (2026-11-26) |
| Application Gateway v1 | **Application Gateway v2** | Retired 28 Apr 2026 | Old drawings still show v1 | [Retirement](https://learn.microsoft.com/azure/application-gateway/v1-retirement) (2026-08-27) |
| Functions Consumption plan (Linux) | **Flex Consumption** plan | Replaced. Retires 30 Sep 2028 | Joins private networks; starts faster | [Consumption](https://learn.microsoft.com/azure/azure-functions/consumption-plan) (2026-12-04) |
| Azure Cosmos DB for MongoDB (vCore) | **Azure DocumentDB** | Renamed 18 Nov 2025 | The old name of Cosmos DB, used again for something else | [Questions and answers](https://learn.microsoft.com/azure/documentdb/faq) (2026-11-07) |
| Azure Synapse Analytics | **Still exists.** New projects: Microsoft Fabric | Not renamed | No end date found | [Difference](https://learn.microsoft.com/azure/synapse-analytics/sql/overview-difference-between-formerly-sql-dw-workspace) (2026-06-02) |
| Foundry Control Plane | **Microsoft Foundry governance** | Renamed in 2026 | Fleet view and cost view are preview | [Status](https://learn.microsoft.com/azure/foundry/concepts/general-availability) (2026-12-16) |

## Exams

| Old exam | Today | Note |
|---|---|---|
| AI-900 | **AI-901** | Retired 30 Jun 2026. The same certification with a new exam |
| AI-102 | **AI-103** | Retired 30 Jun 2026. A different certification: the old one does not convert |

Sources: [retired exams](https://learn.microsoft.com/credentials/support/retired-certification-exams) (2026-11-30) and [AI-103](https://learn.microsoft.com/credentials/certifications/azure-ai-apps-and-agents-developer-associate/) (2026-12-15).

## Five mistakes that people make in interviews

1. **"Azure AI Search is a new product now."** It is the same service with a new label.
2. **"Azure AD B2C is now called Entra External ID."** No. External ID is a separate successor, and B2C keeps its name.
3. **"DocumentDB is the old name of Cosmos DB."** Half true. Since November 2025 it is also a current product.
4. **"Agent Framework is Semantic Kernel with a new name."** It is a new library. And the Microsoft 365 Agents SDK is a third thing.
5. **Saying "Azure AI Foundry", "Azure AI services" and "Cognitive Services" as if all were current.** The platform is Microsoft Foundry, and the ready-made AI family is Foundry Tools.

## Not confirmed

No official date was found for: Azure OpenAI Service to its new name, the role names, and Managed Service Identity. If you find one, open an issue with the link.
