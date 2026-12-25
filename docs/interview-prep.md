# Interview prep

System design scenarios with model answers, and short answers to read aloud. Practise one scenario a week: draw the design on a whiteboard first, then compare with the answer.

## How to answer a design question

1. **Clarify** users, scale, data sensitivity, latency and budget. Write the numbers down.
2. **Sketch** the simplest design that works end to end.
3. **Walk a request** through it.
4. **Stress it:** security, failure, cost, quality. Say what you would measure.
5. **Name trade-offs and decisions** like an ADR: options, choice, consequences.

## Scenario 1: Enterprise RAG assistant for 50,000 employees

*"Design an assistant that answers HR and IT questions from 200,000 documents. People may only see documents they have access to."*

Practise it first in [module 05](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/05-advanced-rag/README.md), [module 11](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/11-identity-and-security/README.md), [module 12](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/12-ai-gateway-and-cost/README.md).

<details>
<summary>Model answer</summary>

- **Ingestion:** connectors from SharePoint and file shares into Blob; an event-driven pipeline (Functions or AI Search indexers) that chunks, embeds and stores each chunk with the document's access control list.
- **Retrieval:** Azure AI Search, hybrid plus semantic ranker; filter by the user's Entra ID groups at query time (security trimming); or agentic retrieval with permission enforcement.
- **Generation:** a mid-size model with a grounding prompt and citations; a smaller model for query rewriting.
- **Front door:** API Management as an AI gateway with per-department token limits and chargeback.
- **Identity:** Entra ID sign-in, on-behalf-of identity passed through; managed identities between services; no keys.
- **Quality:** golden set per domain, groundedness and retrieval metrics in CI, user feedback loop.
- **Scale and cost:** estimate peak questions per minute x tokens per question to size quota; consider PTU when steady traffic is high; cache frequent answers.
- **Trade-off to mention:** security trimming at query time is simpler and always current; pre-split indexes per audience are faster but drift.

</details>

## Scenario 2: Multi-agent claims process with human approval

*"Warranty claims arrive by email. Design agents that check them and prepare a decision, with a human approving anything over 25,000 EUR."*

Practise it first in [module 07](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/07-multi-agent-and-approval/README.md), [module 14](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/14-data-for-ai/README.md).

<details>
<summary>Model answer</summary>

- **Workflow, not chat:** an orchestrated workflow (Microsoft Agent Framework) with typed steps: intake agent extracts fields (Document Intelligence), policy agent checks coverage with RAG over the warranty policy, history agent queries oil-sample records through a tool, decision agent drafts a recommendation.
- **Human in the loop:** the workflow pauses and creates an approval task (Teams or a queue) for amounts over the threshold; state is persisted so it survives restarts.
- **Tools and safety:** tools are least-privilege APIs; write actions need approval; every tool call is logged.
- **Audit trail:** store inputs, retrieved sources, agent outputs and the approver's decision; trace with OpenTelemetry.
- **Evaluation:** a labelled set of past claims; measure decision accuracy, task adherence and tool-call accuracy.
- **Trade-off:** one agent with tools is simpler and often enough; split into several agents only where roles, tools or models really differ.

</details>

## Scenario 3: Secure a GenAI app that handles personal data

Practise it first in [module 09](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/09-evaluation-and-safety/README.md), [module 11](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/11-identity-and-security/README.md).

<details>
<summary>Model answer</summary>

- **Network:** private endpoints for Foundry, Search, Storage and Key Vault; public access off; app in a VNet; inbound through Front Door with WAF or Application Gateway.
- **Identity:** managed identities, local auth off, least-privilege roles, PIM for admins, Conditional Access for users.
- **Data:** classify with Purview; detect and redact personal data at ingestion and in prompts; customer-managed keys if required; data residency (Data Zone or regional deployments).
- **AI-specific:** Prompt Shields, content filters, groundedness checks, red teaming before release.
- **Operations:** Defender for Cloud (including AI threat protection), diagnostic logs to Log Analytics, alerts, an incident runbook.
- **Governance:** DPIA, Responsible AI review, model and data inventory, retention rules for prompts and logs.

</details>

## Scenario 4: AI gateway for 30 teams sharing model capacity

Practise it first in [module 12](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/12-ai-gateway-and-cost/README.md).

<details>
<summary>Model answer</summary>

- API Management in front of several model deployments (and regions); token-limit policy per team (subscription key or Entra app); load balancing with circuit breaking and fallback from PTU to pay-as-you-go; semantic cache for repeated questions.
- Emit token metrics per team for chargeback; dashboards and budget alerts per team.
- Govern MCP servers through the same gateway.
- Trade-offs: central gateway adds a hop and a team to run it, but gives one place for quota, security and cost control.

</details>

## Scenario 5: Copilot Studio front end on a pro-code back end

Practise it first in [module 08](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/08-mcp-and-a2a/README.md), [module 16](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/16-bridge-to-low-code/README.md).

<details>
<summary>Model answer</summary>

- Use Copilot Studio when business users own the conversation, channels are Teams and Microsoft 365 Copilot, and connectors cover most needs; use pro-code when you need custom retrieval, complex orchestration, strict evaluation or unusual hosting.
- Fusion: Copilot Studio handles the channel and simple topics, and calls the pro-code RAG API or MCP server (secured with Entra ID) for heavy lifting.
- Between the two, agree on six things: whose identity arrives, how the network connects, the limits at the busiest hour, who pays for what, who looks first when an answer is wrong, and how a tool changes without breaking the agent.
- Watch licensing and capacity, environment governance and ALM (moving agents from test to production) on the low-code side.

</details>

## Scenario 6: Take a PoC to production

Practise it first in [module 10](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/10-observability/README.md), [module 13](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/13-llmops/README.md), [module 15](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/README.md).

<details>
<summary>Model answer</summary>

- Freeze a golden set and baseline scores; add evaluation gates to CI/CD.
- Infrastructure as code, separate environments, OIDC deployments, no keys.
- Observability: traces with token counts, latency percentiles, error rates, user feedback; alerts.
- Safety: content filters, Prompt Shields, red team report, Responsible AI review.
- Cost: per-request cost model, quota plan, budget alerts.
- Rollback: versioned prompts and models, blue-green or revision-based deploys, feature flags.

</details>

## Scenario 7: AI platform strategy for many teams

*"Thirty teams want generative AI next year. Design what you build centrally, and explain it to the executive committee. The model most teams use retires in nine months, and the AI bill tripled last quarter."*

Best practised at Principal level; see [role-levels.md](role-levels.md).

Practise it first in [module 12](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/12-ai-gateway-and-cost/README.md), [module 13](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/13-llmops/README.md), [module 15](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/README.md).

<details>
<summary>Model answer</summary>

- **Central versus team:** centralise what is risky or wasteful to repeat (landing zone and networking, AI gateway, identity patterns, content safety and logging, the evaluation standard, model access and quota); leave use-case design, prompts, retrieval and UX to teams, inside guardrails.
- **Platform:** an AI landing zone per environment; API Management as the AI gateway with per-team token limits, routing across deployments and regions, and token metrics per team; approved models offered through the gateway, not by handing out endpoints.
- **Governance:** an intake with risk tiers; Responsible AI review scaled to the tier; a model and data inventory; one evaluation and red-team standard that every release passes.
- **FinOps:** showback first, then chargeback per team from gateway token metrics; budgets and alerts per team; pay-as-you-go by default, provisioned capacity only where steady load passes the break-even; batch for offline work. Explain the tripled bill with unit cost (cost per answer or per resolved case) and volume, not totals.
- **Model strategy:** at least two approved model families, pinned versions, a retirement calendar with replacement candidates tested ahead of time, and the gateway so swapping a model does not touch every app. The nine-month retirement becomes a planned migration with an eval gate, not an emergency.
- **Build versus buy:** Copilot Studio when business users own the conversation and connectors cover the need; pro-code for custom retrieval, strict evaluation or unusual hosting; SaaS when the use case is a commodity. Decide per use case with written criteria.
- **For executives:** two pages: the problem in money and risk, three options with cost and risk, the recommendation, what you need (budget, people, mandate), and how success is measured in 90 days.
- **Trade-off to mention:** a central platform slows the first team down and needs a team to run it; it pays back from the third or fourth team through reuse, lower risk and a bill you can explain.

</details>

## Short answers

**RAG.** "Models do not know our documents, so before answering we search them and hand the best passages to the model with strict rules: answer only from these, cite them, and say you don't know otherwise. Quality depends mostly on retrieval, so we measure retrieval and answers separately with a fixed question set."

**Hybrid search.** "Keyword search finds exact codes and names; vector search finds meaning. Hybrid runs both and merges the rankings with Reciprocal Rank Fusion, which usually beats either alone on real user questions."

**Managed identity.** "Instead of keys in config, Azure gives the app its own identity. We grant that identity narrow roles, like read-only on the search index, and turn keys off on the services. Nothing to leak, nothing to rotate."

**MCP.** "MCP is a standard plug for AI tools. Write a tool server once and any MCP-aware agent, from Foundry to Copilot Studio, can discover and call it, with auth and approval controls."

**AI gateway.** "API Management in front of the models: one place for token limits per team, routing across deployments, caching, logging and chargeback."

**Evaluation.** "A fixed set of questions with expected sources and facts. Every change to prompts, models or retrieval runs it, and CI blocks changes that make it worse."

**Private networking.** "Each AI service gets a private IP in our network and its public access is turned off, so data never crosses the internet and only our apps can reach it."

## Microsoft exams

You need no exam to start, and none to finish. The modules fit these Microsoft exams: AI-103 (AI apps and agents), AI-500 (multi-agent solutions), AZ-305 (Azure architecture) and AB-100 (agentic business solutions). The architect pages say which skills they cover. AI-102 and AI-900 ended on 30 June 2026. Sources: [research notes](research-notes.md).
