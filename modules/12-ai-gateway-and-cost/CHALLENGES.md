# Module 12 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C12.1: Two model deployments and different limits per team

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Extend `labs/gateway`: two model deployments behind one address, and a limit that fits each team.

**Done when:**

- The gateway uses a second deployment when the first is over its quota or down, and goes back later. You show both in a log.
- Three teams have different limits per minute and per month, set in one parameter.
- A test calls the gateway with a wrong key, over the minute limit and over the month limit, and gets 401, 429 and 403.
- Fernhollow Assist uses the gateway through a setting, without a model key in its configuration.
- The monthly fixed cost is documented, and teardown leaves nothing behind.

**Hints:** backend pools with priority; circuit breaker; the same deployment name in both places.

### C12.2: A monthly bill for each team

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Show each team what it used, from the logs of the gateway.

**Done when:** a query gives tokens in, tokens out and USD per team and model; prices are in one file with a date; the total for a test day is compared with Azure Cost Management, and the difference is explained; fixed costs are shared by a rule that you justify; calls without token numbers are counted and shown.

### C12.3: Cut the cost of a question in half

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Senior

Lower the cost of a question in Fernhollow Assist by 50% without losing quality.

**Done when:** you try at least three levers one at a time; each has a row with cost per question, hit rate, keyword coverage and groundedness; the best combination passes the release gate; the pull request shows the change and names what became worse.

### C12.4: Build, buy or go direct

**Cost:** Local | **Difficulty:** Advanced | **Level:** Principal

Fernhollow asks for one decision for the next three years: API Management, Azure AI Gateway, an open-source gateway, or no gateway.

**Done when:** an ADR compares the four on cost for 5 and for 50 teams, security, features, lock-in and the people needed to run it; every price has a source and a date, and unknown prices are marked as unknown; it says what would make you change the decision; it includes a plan for the first 90 days.
