# Module 08 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C08.1: Work orders over MCP, used by a Foundry agent

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Host an MCP server for work orders on Container Apps and connect a Foundry agent to it. Creating a work order must need approval.

**Done when:**

- The server runs on Container Apps, uses the official SDK, and refuses callers without a valid Entra ID token for this server.
- It has one read tool and one write tool. They need different permissions, and a test proves it.
- The Foundry agent uses `require_approval` for the write tool and a named list of allowed tools.
- A recorded run shows the approval request, a refusal and an accepted order.
- `azd up` and `azd down` create and remove everything, and the cost is written down.

**Hints:** set the allowed hosts in the SDK, or every request gets HTTP 421. Give the health probe its own path, because the MCP endpoint answers only POST.

### C08.2: Rate limit and audit log

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add a limit per caller and an audit trail to `mcp_server.py`.

**Done when:** each caller has a number of calls per minute from settings; the answer for too many calls is HTTP 429 with `Retry-After`; each call writes one structured log line with caller, tool, result and duration, but no arguments that could hold personal data; tests cover two callers at the same time; one paragraph explains what changes with three copies of the server.

### C08.3: Two agents talk over A2A

**Cost:** Local | **Difficulty:** Advanced | **Level:** Senior

Offer the technician agent over A2A 1.0 and call it from a second program.

**Done when:** the card is served at the well-known path and has every required field; the client sends the version header; a question that takes several steps returns a task whose state the client can follow; a cancelled task stops the agent; the client refuses a card that points to a host outside its list; everything runs offline with the stub model.

### C08.4: MCP policy for the whole organisation

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Teams want to connect agents to MCP servers from inside and outside. Write the rules and the path to approval.

**Done when:** it says who may publish a server and who may connect one; it covers identity, network, data classes, tool changes after approval, logging and removal; it compares a central gateway with direct connections and picks one, with cost; it has a one-page form for a request; it was applied to one internal and one public server as examples.
