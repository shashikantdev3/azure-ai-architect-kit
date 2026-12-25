# Module 06 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C06.1: The technician agent on Microsoft Agent Framework

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Build the technician agent again with Microsoft Agent Framework (Python or .NET), and give it a tool that changes something: `create_work_order`, with an idempotency key so that a retry never creates two orders.

**Done when:**

- The agent has the read tools from this module plus `create_work_order`, and the write tool needs approval.
- Tests run offline with a fake chat client. They cover: approval given, approval refused, and the same order sent twice.
- Limits on tool calls and time are set in code, not left at the default.
- The packages are in a lock file with hashes, separate from the API's lock file.
- A short comparison (lines of code, what the framework gave you, what it hid) is in the pull request.

**Hints:** in Agent Framework a tool runs without approval unless you ask for it. Two versions of the package `agent-framework` (1.26.1 and 1.26.2) stole cloud credentials ([PYSEC-2026-4388](https://osv.dev/vulnerability/PYSEC-2026-4388)). Install exact versions with hashes, and read [supply chain safety](../../docs/supply-chain.md) first.

### C06.2: Answer only for the signed-in user

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Each technician belongs to one site. Make the tools return data only for that site, whatever the model asks for.

**Done when:** the user's site reaches the tools without passing through the model; a test shows that a question about another site is refused even when the model sends a valid turbine ID; the refusal does not say whether that turbine exists; one paragraph explains why a rule in the system prompt is not enough.

### C06.3: A budget for every run

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add a token budget and a time budget to `run_agent`, next to the step limit.

**Done when:** a run stops with its own status for each limit; the user message says what to do next; tests cover each limit without waiting in real time; `scripts/run_agent.py` has a flag for each and prints how much of the budget was used.

### C06.4: Tool design standard

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Ten teams will write tools for agents. Write the two-page standard they must follow.

**Done when:** it covers naming, descriptions, argument checks, errors, identity, read versus write, approval, idempotency, result size, versioning and tests; it has a review checklist of at most 15 points; you applied the checklist to the three tools of this module and list what you would change; it says who can grant an exception.
