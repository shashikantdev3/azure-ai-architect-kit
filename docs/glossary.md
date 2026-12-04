# Glossary

Every keyword in this kit, in plain English first. Add a term when you introduce it in a module.

| Term | Plain English | Where it shows up |
|---|---|---|
| **A2A (Agent2Agent)** | An open protocol for AI agents built by different teams or vendors to talk to each other. Version 1.0, run under the Linux Foundation. | Module 08 |
| **Agentic retrieval** | Azure AI Search lets a model split a question into smaller searches, run them in parallel and merge the results, with citations. | Module 05 |
| **AI gateway** | A front door (usually Azure API Management) between apps and models that controls tokens, cost, routing and logging. | Module 12 |
| **API_STACK** | In this kit, the planned azd setting that will pick which API is deployed: `python` (the default) or `dotnet`. Not wired yet. | `src/Dockerfile.api`, ADR 0009 |
| **azd (Azure Developer CLI)** | A command-line tool that provisions infrastructure and deploys code with one command, `azd up`, and removes it with `azd down`. | Module 00 |
| **Bicep** | Microsoft's language for describing Azure resources as code. It compiles to ARM templates. | `infra/` |
| **BM25** | The classic keyword scoring formula: matching words count, rare words count more, and very long chunks are slightly penalised. Azure AI Search uses it for full-text search. | Module 03 |
| **Budget** | A cost limit in Azure Cost Management that sends alerts. It does not stop spending. | Module 00 |
| **Chunk** | A small piece of a document that is indexed and retrieved on its own. | Module 04 |
| **Citation** | A pointer from a sentence in the answer to the source it came from, like `[2]`. | Module 04 |
| **Container Apps** | Azure's serverless container hosting. Scales to zero when idle. | ADR 0001 |
| **Content Safety / Prompt Shields** | Azure services that detect harmful content and prompt injection attacks. | Module 09 |
| **Cosine similarity** | A score for how close two embeddings point in the same direction: 1 is identical meaning, 0 unrelated. | Module 03 |
| **Data Zone Standard** | A model deployment type that keeps processing inside a data zone such as the EU or US, billed per token. | Module 01 |
| **DefaultAzureCredential** | A helper in the Azure identity library that finds the right sign-in automatically: managed identity in Azure, your azd or az login on a laptop. | ADR 0005 |
| **Deployment (model)** | A named instance of a model in your Foundry resource, with its own capacity. The app calls the deployment name, for example `chat`. | Module 01 |
| **Embedding** | A list of numbers that represents the meaning of text. Similar meanings give similar numbers. | Module 03 |
| **Entra ID** | Microsoft's identity service (formerly Azure Active Directory). Signs in people and apps. | ADR 0005 |
| **Evaluation (eval)** | Measuring an AI system with a fixed set of questions and scores, so you can compare changes with numbers, not feelings. | `eval/` |
| **Exhaustive KNN** | Finding nearest vectors by comparing the question with every vector. Exact but slow at scale; used to measure how much an approximate index (HNSW) misses. | Module 03 |
| **Failure bucket** | In this kit, the reason a golden question failed (not retrieved, ranked low, wrongly refused, facts missing, not cited, missed refusal). Each bucket points to a different fix. | Module 05 |
| **Few-shot prompting** | Putting one or more worked examples in the prompt so the model copies their format and style. Costs tokens on every call. | Module 02 |
| **Foundry (Microsoft Foundry)** | Microsoft's platform for building AI apps and agents, formerly Azure AI Foundry. Holds models, projects, agents and evaluations. | Module 01 |
| **Foundry IQ** | The current brand name for Azure AI Search when used as knowledge for agents. | ADR 0002 |
| **Foundry Local** | A Microsoft runtime that runs small models on your own device, with an OpenAI-compatible API. | ADR 0004 |
| **Global Standard** | A model deployment type where Azure routes your requests to capacity anywhere in the world, billed per token. | Module 01 |
| **Golden set** | The fixed list of test questions with expected answers or sources. | `eval/golden.jsonl` |
| **Groundedness** | A score for whether each claim in an answer is supported by the sources. | Module 09 |
| **Grounding** | Making the model answer from given sources instead of its own memory. | Module 04 |
| **Hallucination** | When a model states something that is not true or not in its sources. | Module 09 |
| **Hit rate** | The share of questions where retrieval found an expected document in the top results. | `eval/` |
| **HNSW** | The algorithm Azure AI Search uses to find nearest vectors fast, trading a little accuracy for speed. | Module 03 |
| **Human in the loop** | A step where a person must approve before an AI agent acts. | Module 07 |
| **Hybrid search** | Running keyword search and vector search together and merging the results. | Module 04 |
| **Ingestion** | Loading documents, chunking, embedding and storing them in the index. | Module 04 |
| **JSON schema** | A description of the fields, types and required parts of a JSON document. Structured outputs use it as the form the model must fill in. | Module 02 |
| **Knowledge base (Foundry IQ)** | The Azure AI Search object that runs agentic retrieval over one or more knowledge sources, such as an index. | Module 05 |
| **Level (challenge)** | In this kit, which kind of judgment a challenge proves: Architect, Senior or Principal. | [role-levels.md](role-levels.md) |
| **LTS (long-term support)** | A .NET release supported for three years. .NET 10 is the current LTS (support ends 14 November 2028); the releases in between are STS, with shorter support. | `src/dotnet` |
| **Managed identity** | An identity Azure gives to a resource (like our Container App) so it can sign in to other services without any password or key. | ADR 0005 |
| **MCP (Model Context Protocol)** | An open standard for giving AI agents tools and data through a common interface. Latest spec 2026-07-28. | Module 08 |
| **Microsoft Agent Framework** | Microsoft's open-source framework for building agents and multi-agent workflows; the successor to Semantic Kernel and AutoGen. | Modules 06 and 07 |
| **Microsoft.Extensions.AI** | .NET libraries with one interface for chat (`IChatClient`) and one for embeddings (`IEmbeddingGenerator`), so the code does not depend on which model provider is behind them. | `src/dotnet` |
| **Model retirement** | The date after which a model version stops working. Before that it is "deprecated": subscriptions that never used it cannot deploy it. | Module 01 |
| **MRR (mean reciprocal rank)** | How high the first correct result is ranked, averaged over questions. 1.0 means always first. | `eval/` |
| **nDCG** | A score from 0 to 1 for whether the relevant results are near the top of the list, not just somewhere in it. | Module 05 |
| **OIDC (OpenID Connect) federation** | Lets GitHub Actions sign in to Azure with short-lived tokens instead of stored secrets. | Deploy test workflow |
| **OpenTelemetry** | An open standard for traces, metrics and logs. Azure Monitor and Foundry tracing use it. | Module 10 |
| **Pre-filter** | Applying a filter (for example site or document type) before the vector search, so you still get k results that all match. The default for new Azure AI Search indexes. | Module 03 |
| **Precision@k / Recall@k** | Precision: how much of the top k is relevant. Recall: how much of what is relevant made it into the top k. | Module 05 |
| **Private endpoint** | A private IP address inside your VNet for an Azure service, so traffic does not cross the public internet. | Module 11 |
| **Profile** | In this kit, a named deployment option: stub, local, free, payg, secure or full (plus env for your own resources). | [profiles.md](profiles.md) |
| **Prompt caching** | Azure reuses work for an identical prompt start (at least 1,024 tokens), and bills those cached input tokens at a lower price. | Module 02 |
| **Prompt injection** | Text that tries to make the model ignore its instructions. Direct: in the question. Indirect: hidden in documents or tool results. | Module 09 |
| **PTU (provisioned throughput)** | Reserved model capacity you pay for by the hour, for predictable latency at high volume. The opposite of pay per token. | Module 15 |
| **Quantisation (vectors)** | Storing each vector number in fewer bits (for example 8 instead of 32) to cut memory and cost, at some loss of accuracy that rescoring can win back. | Module 03 |
| **Query rewriting** | Asking the search the same question in several ways (by a model or by rules) and merging the results, to catch different wording. | Module 05 |
| **Quota (TPM)** | How many tokens per minute a subscription may use for a model, per region and deployment type. Requests above it get HTTP 429. | Module 01 |
| **RAG (retrieval-augmented generation)** | Find relevant passages first, then have the model answer from them. | Module 04 |
| **RBAC (role-based access control)** | Giving identities roles (like "Search Index Data Reader") that allow specific actions. | ADR 0005 |
| **Reasoning tokens** | Tokens a reasoning model spends thinking before it answers. Not shown in the answer, but billed as output tokens. | Module 01 |
| **Red teaming** | Attacking your own AI system on purpose to find unsafe behaviour before others do. | Module 09 |
| **Reranker score** | The semantic ranker's score from 0 (irrelevant) to 4 (answers the question completely). | Module 05 |
| **RRF (Reciprocal Rank Fusion)** | A simple way to merge two ranked lists: items ranked high in either list rise to the top. Used in hybrid search. | Module 04 |
| **Security trimming** | Filtering search results so each user only sees documents they are allowed to see. | Challenge C04.7 |
| **Semantic Kernel** | Microsoft's earlier open-source library for AI apps and agents. Microsoft Agent Framework is its successor; this kit does not use it. | ADR 0010 |
| **Semantic ranker** | An Azure AI Search feature that re-orders the top results using a language model, for better relevance. | Module 05 |
| **Soft delete / purge** | Some Azure resources are kept for a while after deletion (soft delete). Purge deletes them for good. | Module 00 |
| **Structured outputs** | A model feature that makes the reply follow your JSON schema exactly (strict mode), so code can rely on its shape. | Module 02 |
| **System prompt** | The fixed instructions sent to the model with every request, defining its rules and role. | `src/fernhollow/rag.py` |
| **Token** | A piece of a word that models read and write. Models are billed per million tokens. | [costs.md](costs.md) |
| **Top k** | How many search results are passed on, for example the top 4 chunks. | Module 04 |
| **Vector index size** | The memory an index needs for its vectors: roughly chunks x dimensions x bytes per number, plus overhead. Often what decides the search tier. | Module 03 |
| **Well-Architected Framework (WAF)** | Microsoft's guidance for good cloud design across five pillars: reliability, security, cost, operations, performance. | [waf-review.md](architecture/waf-review.md) |
