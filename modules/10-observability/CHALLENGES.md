# Module 10 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C10.1: Cost per question

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Record every model call with the OpenTelemetry GenAI names, and show the cost of a question in an Azure workbook.

**Done when:**

- Model, embedding and search calls have spans with the current GenAI names and token counts, and a test proves that no question or answer text is on them.
- A workbook, deployed with Bicep, shows cost per question, tokens by model and p95 by step, and it uses `ItemCount`.
- Prices are in one place, with the date they were checked.
- The numbers for 20 questions agree with `scripts/run_eval.py` within 5%.
- A screenshot without subscription details is in the pull request.

### C10.2: Alerts with a runbook

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Add the alerts that a person on call needs, and nothing more.

**Done when:** Bicep creates at most four alerts (failures, slow answers, 429 from the model, daily log volume); each links to a short runbook with a first step; you triggered each alert once and noted how long it took to arrive; the monthly cost of the alerts is written down.

### C10.3: One trace across the agent and the MCP server

**Cost:** Local | **Difficulty:** Advanced | **Level:** Senior

The agent of module 06 calls the MCP server of module 08, and today that gives two separate traces. Make it one.

**Done when:** the trace context travels in the HTTP headers; one tree shows the agent, its model calls, each tool call and the work inside the MCP server; a test proves that a tool error appears in both places of the same trace; tool arguments are not recorded.

**Hints:** look up the W3C `traceparent` header.

### C10.4: Observability standard for ten AI products

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Every team at Fernhollow measures something else. Write one standard.

**Done when:** it defines the measures and how each is calculated; it says what may be stored about users, for how long and who can read it; it compares one shared Log Analytics workspace with one for each product and decides; it estimates the monthly cost for ten products; it names what a team may change and what it may not.
