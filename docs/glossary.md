# Glossary

The words of this kit in plain English. The first table is enough for the start. The others are for looking something up, one for each part of the kit.

## Words for your first hour

| Word | Plain English |
|---|---|
| **AI model** | The part that writes text. You send it text, and it sends text back. It knows nothing about your company until you give it your documents. |
| **Stub** | A simple stand-in for the AI model. It copies sentences from the documents, or follows fixed rules. Free, needs no internet, same result every time. |
| **Terminal** | The window in which you type commands. On Windows it is called Terminal or PowerShell. |
| **Virtual environment** (`.venv`) | A folder with the kit's own Python packages, so that your other projects stay as they are. You switch it on in each new terminal. |
| **Repository** (repo) | A project folder on GitHub, with its history. |
| **Clone** | Your own copy of a repository on your computer, made with Git. |
| **Fork** | Your own copy of a repository on GitHub. You need it to propose a change. |
| **Pull request** | Your proposal to take a change into the original repository. |
| **CI (continuous integration)** | Checks that GitHub runs by itself on every change. |
| **Test, pytest** | A small program that checks other code. `pytest` runs all tests in a folder and counts how many pass. With `-x` it stops at the first one that fails. With `-k "words"` it runs only the tests with these words in their name, and calls the others "deselected". |
| **Script** | A small program that you start with one command, such as `python scripts/start.py`. |
| **Endpoint** | The web address at which a service answers. |
| **Nacelle** | The housing at the top of a wind turbine. The machines are in it, and technicians work there. |
| **Yaw** | The turning of the nacelle into the wind. Yaw motors do that. |
| **Lockout** (LOTO) | You switch the turbine off and put your own lock on the switch, so that nobody can start it while you work inside. |

## Finding answers: modules 01 to 05

| Term | Plain English | Where it shows up |
|---|---|---|
| **BM25** | The usual formula for a search by words. Rare words count more, and long texts get no advantage. | Module 03 |
| **Chunk** | A small piece of a manual. The search finds pieces, not whole manuals. | Module 04 |
| **Citation** | The number behind a sentence, such as `[2]`. It says which source the sentence comes from. | Module 04 |
| **Cosine similarity** | How near two embeddings are. 1 means the same direction, 0 means no relation. | Module 03 |
| **Deployment (model)** | A model in Azure, switched on under a name that you choose. The app only knows this name, for example `chat`. | Module 01 |
| **Embedding** | A text, turned into a list of numbers. Texts with a similar meaning get similar numbers. | Module 03 |
| **Failure bucket** | The reason why a test question failed. For example: the page was not found, or a fact is missing in the answer. | Module 05 |
| **Foundry (Microsoft Foundry)** | The place in Azure for AI models and agents. Its earlier name was Azure AI Foundry. | Module 01 |
| **Golden set** | The list of test questions with known answers, in `eval/golden.jsonl`. | Module 01 |
| **Hit rate** | For how many of the test questions the search found the right document. | Module 01 |
| **Hybrid search** | A search by words and a search by meaning, joined into one list. | Module 03 |
| **JSON schema** | The description of a form: which fields it has, and what goes into each field. | Module 02 |
| **MRR (mean reciprocal rank)** | How high up the right document is, on average. 1 means always in first place. | Module 03 |
| **Quota (TPM)** | How many tokens a minute you may use. If you ask for more, Azure answers "too busy" (HTTP 429). | Module 01 |
| **RAG (retrieval-augmented generation)** | First find the right pages, then let the model write an answer from them. | Module 04 |
| **RRF (Reciprocal Rank Fusion)** | A simple way to join two result lists. What is near the top in both lists wins. | Module 03 |
| **Structured outputs** | The model must fill in a form, so that a program can read the answer. | Module 02 |
| **Token (model)** | A piece of a word. Models read and write tokens, and you pay for each of them. | [Costs](costs.md) |

### More words from the architect pages 01 to 05

| Term | Plain English | Where it shows up |
|---|---|---|
| **Agentic retrieval** | Azure AI Search lets a model split a question into smaller searches, run them in parallel and merge the results, with citations. | Module 05 |
| **Data Zone Standard** | A model deployment type that keeps processing inside a data zone such as the EU or US, billed per token. | Module 01 |
| **Exhaustive KNN** | Finding nearest vectors by comparing the question with every vector. Exact but slow at scale; used to measure how much an approximate index (HNSW) misses. | Module 03 |
| **Few-shot prompting** | Putting one or more worked examples in the prompt so the model copies their format and style. Costs tokens on every call. | Module 02 |
| **Global Standard** | A model deployment type where Azure routes your requests to capacity anywhere in the world, billed per token. | Module 01 |
| **Grounding** | Making the model answer from given sources instead of its own memory. | Module 04 |
| **HNSW** | The algorithm Azure AI Search uses to find nearest vectors fast, trading a little accuracy for speed. | Module 03 |
| **Ingestion** | Loading documents, chunking, embedding and storing them in the index. | Module 04 |
| **Knowledge base (Foundry IQ)** | The Azure AI Search object that runs agentic retrieval over one or more knowledge sources, such as an index. | Module 05 |
| **Model retirement** | The date after which a model version stops working. Before that it is "deprecated": subscriptions that never used it cannot deploy it. | Module 01 |
| **nDCG** | A score from 0 to 1 for whether the relevant results are near the top of the list, not just somewhere in it. | Module 05 |
| **Pre-filter** | Applying a filter (for example site or document type) before the vector search, so you still get k results that all match. The default for new Azure AI Search indexes. | Module 03 |
| **Precision@k / Recall@k** | Precision: how much of the top k is relevant. Recall: how much of what is relevant made it into the top k. | Module 05 |
| **Prompt caching** | Azure reuses work for an identical prompt start (at least 1,024 tokens), and bills those cached input tokens at a lower price. | Module 02 |
| **PTU (provisioned throughput)** | Reserved model capacity you pay for by the hour, for predictable latency at high volume. The opposite of pay per token. | Modules 01 and 12 |
| **Quantisation (vectors)** | Storing each vector number in fewer bits (for example 8 instead of 32) to cut memory and cost, at some loss of accuracy that rescoring can win back. | Module 03 |
| **Query rewriting** | Asking the search the same question in several ways (by a model or by rules) and merging the results, to catch different wording. | Module 05 |
| **Reasoning tokens** | Tokens a reasoning model spends thinking before it answers. Not shown in the answer, but billed as output tokens. | Module 01 |
| **Reranker score** | The semantic ranker's score from 0 (irrelevant) to 4 (answers the question completely). | Module 05 |
| **Semantic ranker** | An Azure AI Search feature that re-orders the top results using a language model, for better relevance. | Module 05 |
| **Top k** | How many search results are passed on, for example the top 4 chunks. | Module 04 |
| **Vector index size** | The memory an index needs for its vectors: roughly chunks x dimensions x bytes per number, plus overhead. Often what decides the search tier. | Module 03 |

## Agents, tests and operation: modules 06 to 10

| Term | Plain English | Where it shows up |
|---|---|---|
| **A2A (Agent2Agent)** | An open protocol for AI agents built by different teams or vendors to talk to each other. Version 1.0, run under the Linux Foundation. | Module 08 |
| **Agent** | A program in which a model decides the next step, such as which tool to use, inside limits that your code sets. | Module 06 |
| **Agent card** | A small public file in which an agent says what it can do and how to reach it. Part of A2A. | Module 08 |
| **App registration** | The entry of your app in Entra ID. It has an ID, and it says who may ask for access to the app. | Modules 08 and 16 |
| **Approval** | A stop where a person reads exactly what will happen and says yes or no. If the plan changes afterwards, the yes no longer counts. | Module 07 |
| **Attack success rate** | The share of attacks that got through. Lower is better. | Module 09 |
| **Audience, issuer** | Two fields in a sign-in token. Audience: which app the token is for. Issuer: who made it. Check both. | Module 08 |
| **Claim** | One fact inside a sign-in token, such as the user's name or role. | Modules 08 and 11 |
| **Content Safety / Prompt Shields** | Azure services that detect harmful content and prompt injection attacks. | Module 09 |
| **DNS rebinding** | An attack in which a web page in your browser talks to a program on your own computer. | Module 08 |
| **Error budget** | How many failures your goal allows in a period. When it is used up, repairs go before new features. | Module 10 |
| **Groundedness** | A score for whether each claim in an answer is supported by the sources. | Module 09 |
| **Hallucination** | When a model states something that is not true or not in its sources. | Module 09 |
| **Hash, fingerprint** | A short code made from a text. Change one letter and the code is different. | Modules 07 and 13 |
| **Human in the loop** | A step where a person must approve before an AI agent acts. | Module 07 |
| **Idempotent** | Doing it twice gives the same result as doing it once. Needed because messages and retries can arrive twice. | Modules 07 and 14 |
| **JSON-RPC** | A simple way to call a function on another machine: a JSON message with a method name and parameters. | Module 08 |
| **Judge (LLM as a judge)** | A model that scores the answers of another model. It needs to be checked against people first. | Module 09 |
| **Kappa** | How well two judges agree, after removing agreement by luck. 1 is perfect, 0 is luck. | Module 09 |
| **KQL** | The query language of Azure logs. You read it from top to bottom. | Module 10 |
| **MCP (Model Context Protocol)** | An open standard for giving AI agents tools and data through a common interface. Latest spec 2026-07-28. | Module 08 |
| **Microsoft Agent Framework** | Microsoft's open-source framework for building agents and multi-agent workflows; the successor to Semantic Kernel and AutoGen. | Modules 06 and 07 |
| **On-behalf-of** | A server exchanges the user's token for a new one, made for the next service. The user's rights stay the same. | Module 08 |
| **OpenTelemetry** | An open standard for traces, metrics and logs. Azure Monitor and Foundry tracing use it. | Module 10 |
| **p95** | 95 of 100 requests are faster than this. It shows the slow ones, which an average hides. | Module 10 |
| **Prompt injection** | Text that tries to make the model ignore its instructions. Direct: in the question. Indirect: hidden in documents or tool results. | Module 09 |
| **Red teaming** | Attacking your own AI system on purpose to find unsafe behaviour before others do. | Module 09 |
| **Sampling** | Keeping only some of the traces to save money. Each kept one says how many it stands for. | Module 10 |
| **Scope (permission)** | What a user allows an app to do in their name, such as `read`. In the token it is the field `scp`. | Modules 08 and 16 |
| **SLA and SLO** | SLA: a contract with money back. SLO: your own goal, usually stricter in what it measures. | Modules 10 and 15 |
| **Span, trace** | A trace is the story of one request. A span is one step in it, with a start and an end. | Module 10 |
| **Stateless** | The server remembers nothing between two requests, so any copy of it can answer. | Module 08 |
| **Streamable HTTP** | The way MCP messages travel over the internet: normal web requests to one address. | Modules 08 and 16 |
| **Tenant** | Your organisation's own area in Microsoft's cloud, with its users, apps and rules. | Modules 08 and 16 |
| **Token (sign-in)** | A kind of entry ticket. You get it when you sign in, and a service checks it before it lets you in. | Module 08 |
| **Tool (function calling)** | A function that the model may ask your code to run. The model only asks; your code decides. | Module 06 |
| **Workflow** | Steps in a fixed order that your code controls. Agents can work inside some of the steps. | Module 07 |

## Security, cost, releases and data: modules 11 to 16

| Term | Plain English | Where it shows up |
|---|---|---|
| **Activity map** | A picture in Copilot Studio of what the agent did for one question: which tools ran, with which inputs. | Module 16 |
| **AI gateway** | A front door (usually Azure API Management) between apps and models that controls tokens, cost, routing and logging. | Module 12 |
| **Audit and deny (Azure Policy)** | Audit only reports what breaks a rule. Deny stops it. | Module 15 |
| **Availability zone** | One of several separate buildings in an Azure region. Using two or three protects against the failure of one. | Module 15 |
| **Azure Policy** | Rules that Azure checks when a resource is created or changed, such as "keys must be off". | Modules 11 and 15 |
| **Base64** | Any data, written with letters, digits and a few signs such as `=`, so that it survives every transport. It is not a protection: everybody can turn it back. | Module 11 |
| **Blue-green, canary** | Blue-green: the new version runs beside the old one, then you switch. Canary: a small part of the users gets it first. | Module 13 |
| **Client secret** | A password for an app. It expires. A managed identity needs none. | Module 16 |
| **Contract (between services)** | What two teams promise each other, such as names and inputs of tools. A change that breaks it needs a plan and a date. | Module 16 |
| **Copilot Credits** | The currency of Copilot Studio. Most answers and tool calls cost some. | Module 16 |
| **Custom connector** | A description of your service, so that Power Platform and Copilot Studio can call it. | Module 16 |
| **Data policy (Power Platform)** | Rules of the administrator that say which connectors may be used, and which ones together. Also called DLP policy. | Module 16 |
| **Federated credential** | A setting in Entra ID that says: trust this repository and this environment. It replaces a stored password. | Module 13 |
| **Fine-tuning** | Training a model further with your own examples. Good for style and format, not reliable for facts. | Module 15 |
| **Generative orchestration** | A setting in Copilot Studio: a model picks the tools, instead of fixed rules. | Module 16 |
| **Harness (Copilot Studio)** | The engine that runs an agent. Copilot Studio has three, with different features and prices. | Module 16 |
| **Ingress** | The way into an app from outside. It says who can reach the app at all. | Module 11 |
| **Landing zone** | Azure prepared for new apps: subscriptions, network, rules and logs exist before the first app arrives. | Module 15 |
| **Ledger (index sync)** | In this kit, a file that remembers which documents are in the index, so that only changes are loaded. | Module 14 |
| **Low-code** | Building software mostly by clicking and writing sentences instead of code. | Module 16 |
| **NSG (network security group)** | A list of allow and deny rules for traffic in a network. | Module 11 |
| **Partition key** | The field by which Cosmos DB spreads records. It cannot be changed later. | Module 14 |
| **Private DNS zone** | An address book that is valid only inside your network. Without it, apps do not find a private endpoint. | Module 11 |
| **Private endpoint** | A private IP address inside your VNet for an Azure service, so traffic does not cross the public internet. | Module 11 |
| **Release record** | In this kit, the list of everything that can change an answer: code, model, prompt, search settings, index, documents, golden set. | Module 13 |
| **RTO and RPO** | RTO: how long you may be down. RPO: how much data you may lose, measured in time. | Module 15 |
| **RU (request unit)** | The currency of Cosmos DB. Reading one small record by its ID costs about 1. | Module 14 |
| **Semantic cache** | A store of earlier answers. A new question that means nearly the same gets the stored answer. | Module 12 |
| **Showback, chargeback** | Showback: a team sees its costs. Chargeback: a team pays them. | Module 12 |
| **Smoke test** | A short test right after a deployment: does it start, and does it answer one question? | Module 13 |
| **Solution (Power Platform)** | A package that moves an agent and its parts from test to production. | Module 16 |
| **Swagger, OpenAPI** | A file that describes an API: addresses, inputs, answers, sign-in. Version 2.0 is called Swagger. Custom connectors read only this one. | Module 16 |
| **Token limit (gateway)** | A rule in the AI gateway: this team may use so many tokens per minute. | Module 12 |
| **VNet (virtual network)** | A private network inside Azure. Only what is connected to it can reach what is inside. | Module 11 |
| **Web application firewall (WAF)** | A filter in front of a web page that stops known attacks. In Microsoft's pages, WAF can also mean the Well-Architected Framework. | Module 11 |
| **What-if** | A preview of what a deployment would change. Helpful, but not a guarantee. | Module 13 |

## Azure and this kit

| Term | Plain English | Where it shows up |
|---|---|---|
| **ADR (architecture decision record)** | One page that says what was decided, why, and what it costs you. | [architecture](architecture/README.md#decisions), module 15 |
| **azd (Azure Developer CLI)** | A command-line tool that provisions infrastructure and deploys code with one command, `azd up`, and removes it with `azd down`. | Module 00 |
| **Bicep** | Microsoft's language for describing Azure resources as code. It compiles to ARM templates. | `infra/` |
| **Budget** | A cost limit in Azure Cost Management that sends alerts. It does not stop spending. | Module 00 |
| **C4 diagram** | A way to draw a system in levels, from far away to close up. | [Architecture](architecture/README.md) |
| **Container Apps** | Azure's serverless container hosting. Scales to zero when idle. | ADR 0001 |
| **DefaultAzureCredential** | A helper in the Azure identity library that finds the right sign-in automatically: managed identity in Azure, your azd or az login on a laptop. | ADR 0005 |
| **Entra ID** | Microsoft's identity service (formerly Azure Active Directory). Signs in people and apps. | ADR 0005 |
| **Evaluation (eval)** | Measuring an AI system with a fixed set of questions and scores, so you can compare changes with numbers, not feelings. | `eval/` |
| **Foundry IQ** | The new name of Azure AI Search since November 2026. Before that, it meant only a knowledge layer on top of it. See [old and new names](service-names.md). | ADR 0002 |
| **Foundry Local** | A Microsoft runtime that runs small models on your own device, with an OpenAI-compatible API. | ADR 0004 |
| **Hook** | A script that runs by itself before or after a step, for example after a deployment. | `azure.yaml` |
| **Level (challenge)** | In this kit, which kind of judgment a challenge proves: Architect, Senior or Principal. | [role-levels.md](role-levels.md) |
| **LTS (long-term support)** | A .NET release supported for three years. .NET 10 is the current LTS (support ends 14 November 2028); the releases in between are STS, with shorter support. | `src/dotnet` |
| **Managed identity** | An identity Azure gives to a resource (like our Container App) so it can sign in to other services without any password or key. | ADR 0005 |
| **Microsoft.Extensions.AI** | .NET libraries with one interface for chat (`IChatClient`) and one for embeddings (`IEmbeddingGenerator`), so the code does not depend on which model provider is behind them. | `src/dotnet` |
| **OIDC (OpenID Connect) federation** | Lets GitHub Actions sign in to Azure with short-lived tokens instead of stored secrets. | Deploy test workflow |
| **Profile** | In this kit, a named deployment option: stub, local, free, payg, secure or full (plus env for your own resources). | [profiles.md](profiles.md) |
| **RBAC (role-based access control)** | Giving identities roles (like "Search Index Data Reader") that allow specific actions. | ADR 0005 |
| **Security trimming** | Filtering search results so each user only sees documents they are allowed to see. | Challenge C04.7 |
| **Semantic Kernel** | Microsoft's earlier open-source library for AI apps and agents. Microsoft Agent Framework is its successor; this kit does not use it. | ADR 0010 |
| **Soft delete / purge** | Some Azure resources are kept for a while after deletion (soft delete). Purge deletes them for good. | Module 00 |
| **System prompt** | The fixed instructions sent to the model with every request, defining its rules and role. | `src/fernhollow/rag.py` |
| **Well-Architected Framework (WAF)** | Microsoft's guidance for good cloud design across five pillars: reliability, security, cost, operations, performance. | [waf-review.md](architecture/waf-review.md) |
