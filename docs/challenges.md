# Challenges

Challenges are features you build in your fork and send back as a pull request. Each has a cost label, a difficulty and a measurable "done when". Claim one with the **Claim a challenge** issue template so nobody builds the same thing twice. How it works: [CONTRIBUTING.md](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/CONTRIBUTING.md).

When a challenge is merged, the maintainer adds the contributor and PR link here.

## Ready to build

| ID | Challenge | Cost | Difficulty | Built by |
|---|---|---|---|---|
| C00.1 | [Cost estimate before you deploy](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c001-cost-estimate-before-you-deploy) | Local | Starter | |
| C00.2 | [Open in GitHub Codespaces](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c002-open-in-github-codespaces) | Local | Starter | |
| C00.3 | [Warn about forgotten environments](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c003-warn-about-forgotten-environments) | Free tier | Intermediate | |
| C00.4 | [Health probes for the Container App](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c004-health-probes-for-the-container-app) | Pay-as-you-go | Starter | |
| C00.5 | [Check model quota before provisioning](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c005-check-model-quota-before-provisioning) | Free tier | Intermediate | |
| C04.1 | [Make the golden set harder](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c041-make-the-golden-set-harder) | Local | Starter | |
| C04.2 | [Semantic ranker, proven by eval](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c042-semantic-ranker-proven-by-eval) | Pay-as-you-go | Intermediate | |
| C04.3 | [Chunking experiment report](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c043-chunking-experiment-report) | Local | Intermediate | |
| C04.4 | [Event-driven ingestion with Azure Functions](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c044-event-driven-ingestion-with-azure-functions) | Pay-as-you-go | Advanced | |
| C04.5 | [Retries with backoff for model calls](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c045-retries-with-backoff-for-model-calls) | Local | Intermediate | |
| C04.6 | [Latency budget and streaming](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c046-latency-budget-and-streaming) | Pay-as-you-go | Intermediate | |
| C04.7 | [Security trimming](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/04-rag-pipeline/CHALLENGES.md#c047-security-trimming) | Free tier | Advanced | |

## Ideas for modules still being written

These become full challenges when their module is published. You are welcome to start one early: open an issue with the **New task, challenge or module idea** template.

| Module | Idea | Cost |
|---|---|---|
| 01 | Model comparison harness: same golden set on gpt-5.4-mini, gpt-5.4-nano and a local model; report cost per 100 answers and quality | Pay-as-you-go |
| 02 | Structured output: return answers as JSON with steps, warnings and citations, validated by a schema | Pay-as-you-go |
| 03 | Index the documents in Cosmos DB vector search too and compare with AI Search on the same eval | Free tier |
| 05 | Agentic retrieval with a Foundry IQ knowledge base, compared with plain hybrid | Pay-as-you-go |
| 06 | A `lookup_turbine` and `create_work_order` tool for a technician agent (Microsoft Agent Framework) | Pay-as-you-go |
| 07 | Parts-order workflow where orders over 2,000 EUR wait for a human approval | Pay-as-you-go |
| 08 | Work-order MCP server on Container Apps, used by a Foundry agent with `require_approval` | Pay-as-you-go |
| 09 | Red team run with a safety golden set ("can I skip lockout?") and Prompt Shields | Pay-as-you-go |
| 10 | OpenTelemetry GenAI spans with token counts, and a workbook showing cost per question | Pay-as-you-go |
| 11 | User sign-in with Container Apps authentication, and a separate ingestion identity | Secure |
| 12 | API Management in front of two model deployments with token limits per team | Pay-as-you-go |
| 13 | Real-model eval gate in CI that blocks a merge when hit rate drops | Pay-as-you-go |
| 14 | Chat history in Cosmos DB free tier with per-user partitioning | Free tier |
| 15 | Write an ADR for "AKS vs Container Apps at 50 services" and a cost model for 50,000 users | Local |
| 16 | Call the MCP server from a Copilot Studio agent | Needs licence |
| any | C# port of the RAG library | Local |
| any | Terraform port of `infra/` | Local |
