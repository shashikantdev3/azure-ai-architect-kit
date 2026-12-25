# Module 07 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C07.1: Parts orders over 2,000 EUR wait for a person

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Build a parts-order workflow with an agent that prepares the order. The team lead has agreed that orders up to 2,000 EUR go through without a question; larger orders wait for the right person. Use Microsoft Agent Framework workflows, or extend `workflow.py` and explain why.

**Done when:**

- The threshold is a rule in code. The model cannot change it, and a test tries: an order split into two parts of 1,500 EUR for the same turbine still waits.
- The workflow survives a restart while it waits.
- The approval is bound to the order, expires, and cannot come from the requester.
- A repeated approval or a retry creates one order.
- The approver has the role that [parts-ordering.md](../../data/docs/parts-ordering.md) names for that amount.
- Every test runs offline.

### C07.2: Approval in the web page

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Give the visit workflow an HTTP API and a small page where an approver reads and decides.

**Done when:** there are endpoints to plan, read, decide and publish; planning returns at once and the page shows progress; the decision request carries the code of the plan; refusals use a fitting HTTP status (409 for a changed plan, 410 for an expired one); the page shows blockers before the plan text; tests cover the API.

### C07.3: Does the team beat the single agent?

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Senior

Compare one agent, three agents, and three agents with a reviewer on the same ten visit requests.

**Done when:** ten cases with expected facts are in the repo; a script reports facts found, wrong facts, model calls, tokens, seconds and cost for each design; each case ran at least three times, and the spread is shown; one page recommends a design and says at which number of visits per month the answer would change.

### C07.4: Approval policy for agents

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Fernhollow will have twenty agents that can act. Write the policy that says when a person must approve.

**Done when:** it sorts actions by harm and by how easily they can be undone; it says for each class: automatic, approve before, or review after; it names who approves, for how long an approval is valid, and what happens when nobody answers; it has a measure for "people click yes without reading" and a response to it; it was tested on five real examples from modules 06 to 08.
