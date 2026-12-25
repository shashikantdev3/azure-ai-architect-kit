# Module 16 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C16.1: The bridge in a real tenant

**Cost:** Needs licence + Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Prove what this module could only read about: a Copilot Studio agent uses the MCP server as the user who asks.

**Done when:**

- The server runs on Azure behind HTTPS with a token check, not through a tunnel to a laptop.
- Two test users ask the same question, and the server log shows two different callers.
- The protocol version that Copilot Studio uses is written down, with the date.
- A wrong audience, a missing permission and a user without access were tried, and each result is described.
- `docs/verification.md` has a dated entry. Screenshots show no names, addresses or IDs of a real tenant.
- Everything is deleted afterwards, and the cost is written down.

**Hints:** log the `oid` claim, never the token. Start with task 16.6. For the hosting, see challenge C08.1.

### C16.2: Safety procedures word for word in an agent

**Cost:** Needs licence | **Difficulty:** Intermediate | **Level:** Architect

A lockout/tagout procedure must reach the technician word for word.

**Done when:** an API operation returns one procedure as it is written, with its version and source; the connector file describes it, and a test proves that both agree; the agent shows the text unchanged for ten different questions, compared by a script and not by eye; an unknown procedure gives a clear message and no invented text; a short note explains why this is not an MCP tool.

### C16.3: Retire a tool without breaking anybody

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Rename `find_parts` in a way that no agent notices.

**Done when:** old and new names work at the same time and share one implementation; the old description tells the agent to prefer the new tool; the server counts calls per name, without arguments; the old tool has an end date in one place, and a test fails when the date has passed and it is still there; `scripts/lowcode.py check` reports both steps correctly; one page describes the timetable for the other team.

### C16.4: Rules for thirty low-code agents

**Cost:** Local | **Difficulty:** Advanced | **Level:** Principal

Every department now builds agents, and all of them want to connect to your services. Write the rules.

**Done when:** it says who may build, who approves and how long that takes; services are in classes by risk, with a rule for each class on identity, network and data policy; one page compares a central gateway with direct connections and picks one, with cost; the limits per environment are shared out for the busiest hour; it says who pays for credits and who for tokens; an unused agent is found and switched off; the rules were applied to one harmless and one critical agent as examples.
