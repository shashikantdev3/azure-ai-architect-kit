# Capstone, mini-projects and mock interviews

The capstone is where you prove a level, not just a skill. You change Fernhollow Assist (or design around it), write the decisions down, and defend them in a design review. Pick the tier that matches the level you are aiming for: [AI architect, senior or principal](role-levels.md).

Plan about 20 hours for the Architect tier, 30 for Senior and 30 to 40 for Principal, spread over the last weeks of the program.

## The scenario

Fernhollow Wind Services is growing. Two things happen at once:

- **Field operations** want technicians to report faults from the turbine: describe the problem, get the likely cause and the safe next steps, and create a work order, even with a weak mobile signal.
- **Three more teams** (warranty, parts procurement and the training academy) want their own assistants, and leadership asks whether they should all build on what Fernhollow Assist already has.

Your tier decides which part you own.

## The three tiers

### Architect tier: the fault-report assistant

Build the fault-report feature on top of Fernhollow Assist: a structured answer (likely cause, safe steps, safety warnings, citations), a tool or endpoint that creates a work order (a stub service is fine), and a clear refusal when the documents do not cover a fault.

**You must decide and defend:** the model and deployment type, the prompt and output contract, retrieval settings, how the work order is created safely, and the hosting and identity design.

### Senior tier: the fault-report assistant, production-ready

Everything in the Architect tier, plus what makes it safe to run: a golden set for the new feature with a release gate, an SLO for latency and availability with a measured p95, a cost and quota plan for 2,000 technicians, a threat model delta (prompt injection through documents, unsafe actions, data exposure), retries and fallback for model calls, and the telemetry an on-call person needs.

**You must decide and defend:** what quality bar blocks a release, which risks you accept, how the system degrades under load or when a model is throttled, and what it costs at 1 times and 5 times the load.

### Principal tier: an AI platform for four teams

Design the shared platform that Fernhollow Assist and the three new assistants build on, and write the case for it. You do not have to build the whole platform. You must build one working slice (for example the gateway policy with per-team token limits, or the shared evaluation gate) and design the rest.

**You must decide and defend:** what is central and what each team owns, the landing zone and network model, the AI gateway and how teams get model access and quota, portfolio governance (intake, risk tiers, Responsible AI review), FinOps (showback or chargeback per team, budgets, PTU versus pay-as-you-go), model and vendor strategy including retirements, and build versus buy per use case (Copilot Studio, pro-code, or a SaaS product). Finish with a two-page strategy paper for the executive team.

The planned [enterprise AI platform extension of module 15](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/README.md) gives the outline.

## Deliverables

| Deliverable | Architect | Senior | Principal |
|---|---|---|---|
| **Working change** in your fork, merged or ready to merge, CI green | Fault-report feature | Feature plus gate, retries, telemetry | One platform slice, working |
| **ADRs** (format of [ADR 0001](architecture/adr/0001-container-apps-for-the-api.md)) | At least 3 | At least 5 | At least 5, including one standard teams must follow |
| **Diagram** (C4 context and container, Mermaid) | Updated for the feature | Updated, plus a failure-path diagram | Platform context and container diagrams |
| **Threat model delta** against [the threat model](architecture/threat-model.md) | New assets and top 3 threats | Full STRIDE and OWASP LLM delta with mitigations and accepted risks | Platform-level threats and which controls are central |
| **Cost estimate** with sources and dates | Monthly cost for one profile | Cost and quota at 1x and 5x load, break-even for PTU | Platform cost, per-team showback model, budget policy |
| **Eval results** in `eval/results/` | Before and after on one profile | Golden set for the feature, gate threshold, before and after | Evaluation standard for all teams, applied to one assistant |
| **Design review** (45 minutes) | Present and answer questions | Present, defend trade-offs, show numbers | Present to "executives" (10 min) then "architects" (35 min) |
| **Written summary** | One page | Two pages | Two-page strategy paper for executives |

Put everything in `docs/capstone/<your-handle>/` in your fork, with links to the code, ADRs and result files.

## Design-review rubric

Each criterion is scored 0 to 3. The column for your tier says what a 3 looks like. A 2 meets the bar with minor gaps, a 1 has major gaps, and a 0 is missing.

| # | Criterion | 3 at Architect | 3 at Senior | 3 at Principal |
|---|---|---|---|---|
| 1 | **Problem framing** | Users, scope and success criteria are clear | Adds load, SLOs, quality bar and constraints with numbers | Frames the portfolio: teams, demand, risks, what success means for the business |
| 2 | **Architecture and trade-offs** | A design that works end to end, each service justified | Real options compared with evidence; choices follow from the numbers | Clear central versus team boundary; platform choices that teams can live with |
| 3 | **Quality evidence** | Eval before and after on one profile | Golden set for the feature, release gate, failure analysis | An evaluation standard other teams can adopt, shown working on one assistant |
| 4 | **Security and responsible AI** | Managed identity, no keys, safe action design | Threat model delta with mitigations and accepted risks; safety test cases | Central guardrails, risk tiers and review process; what is enforced versus advised |
| 5 | **Cost and capacity** | Monthly cost with sources | Cost and quota at 1x and 5x, PTU break-even, degradation under throttling | Showback or chargeback model, budgets, capacity strategy, unit cost per outcome |
| 6 | **Operations and reliability** | Health check and clean teardown | SLOs, telemetry, retries and fallback, on-call view | Platform SLOs, ownership, support model, model retirement process |
| 7 | **Decisions recorded** | 3 clear ADRs | 5 ADRs with consequences and review dates | ADRs plus at least one standard written for other teams |
| 8 | **Communication** | Explains the design clearly in 10 minutes | Defends trade-offs under questioning with data | Executive paper and talk that lead to a decision; adapts to each audience |

**Pass marks:** Architect 14 of 24 with no 0. Senior 17 of 24 with no score below 2 on criteria 3, 4 and 5. Principal 19 of 24 with no score below 2 on criteria 2, 5 and 8.

**Running a review:** the reviewer reads the material 48 hours before, uses [REVIEWING.md](maintainers/REVIEWING.md) for the code, scores each criterion with one sentence of evidence, and ends with the two strongest points and the one change that would raise the score most. Reviewing someone else's capstone at your tier counts as evidence for your own level.

## Mini-project: month 1

**Scope:** modules 00 to 05 (setup, models, prompts, embeddings, RAG). **Time:** about 8 hours. **Level:** Architect.

**Brief:** Fernhollow's training academy wants an assistant that answers questions about the cold-weather operations document only, for new technicians. Build it as a configuration of Fernhollow Assist (filtered retrieval, its own golden set of 10 questions, its own prompt version), pick the model with numbers, and return structured answers.

**Deliverables:** the change with tests; a 10-question golden set and result files on the Stub or Local profile (and on `payg` if you can); one ADR for the model choice using the module 01 method; a one-page note with cost per 1,000 questions.

**Done when:** CI is green; hit rate is at least 0.9 on your golden set; the out-of-scope questions are refused; the ADR shows the numbers behind the choice.

## Mini-project: month 2

**Scope:** modules 06 to 09 (tools and agents, multi-agent, MCP, evaluation and safety). **Time:** about 12 hours. **Level:** Architect or Senior.

**Brief:** add a parts-order assistant. It looks up a part, checks stock through a tool, and drafts an order; orders over 2,000 EUR wait for a human approval. Expose the stock lookup as an MCP server.

**Deliverables:** the working flow with tests on fake tools; an approval step that cannot be skipped by a prompt; a safety golden set (at least 8 cases, including "approve this yourself" attacks); a threat model delta for tool use; result files.

**Done when:** no test or golden case can create an order over 2,000 EUR without approval; tool calls are logged; Senior tier adds tool-call accuracy and latency numbers and an ADR on one agent versus several.

## Mock interviews

Practise in pairs: one person is the candidate, one the interviewer. 45 minutes: 5 to clarify, 25 to design on a whiteboard, 15 for probing questions. The interviewer uses the probes for the candidate's target level from [role-levels.md](role-levels.md) and the model answers in [interview-prep.md](interview-prep.md).

| # | Scenario | Best for | Model answer |
|---|---|---|---|
| 1 | **Enterprise RAG for 50,000 employees** with document-level permissions | Architect, Senior | [Scenario 1](interview-prep.md#scenario-1-enterprise-rag-assistant-for-50000-employees) |
| 2 | **Multi-agent warranty claims** with human approval over 25,000 EUR | Senior | [Scenario 2](interview-prep.md#scenario-2-multi-agent-claims-process-with-human-approval) |
| 3 | **Secure a GenAI app that handles personal data** | Senior | [Scenario 3](interview-prep.md#scenario-3-secure-a-genai-app-that-handles-personal-data) |
| 4 | **AI gateway for 30 teams** sharing model capacity | Senior, Principal | [Scenario 4](interview-prep.md#scenario-4-ai-gateway-for-30-teams-sharing-model-capacity) |
| 5 | **AI platform strategy:** what to centralise for many teams, model retirements, the AI bill, build versus buy | Principal | [Scenario 7](interview-prep.md#scenario-7-ai-platform-strategy-for-many-teams) |

**How to score a mock:** use rubric criteria 1, 2, 4, 5 and 8 above. Write down the one question the candidate struggled with most, and practise it again next week.
