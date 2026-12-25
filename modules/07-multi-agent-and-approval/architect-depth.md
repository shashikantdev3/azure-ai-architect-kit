# Module 07, architect depth: Several agents and human approval

For your second visit, after the tasks in [module 07](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

**In the code:** `src/fernhollow/workflow.py` and `scripts/run_visit.py`. The three agents reuse the loop and the tools of module 06.

**Start with one agent.** Add a second one for a reason you can name: different permissions, a tool list that became too long, work that can run in parallel, or another team that owns that part. Every extra agent adds model calls, delay and one more place to lose information.

**The usual patterns:**

| Pattern | Who decides the next step | Use it for |
|---|---|---|
| Sequential | Your code: A, then B, then C | Draft, review, format |
| Concurrent | Your code: A and B together, then combine | Independent checks, like parts and safety here |
| Handoff | The agent passes the user to another agent | Service desk: triage, then a specialist |
| Group chat | A manager function picks the next speaker | Review with several viewpoints |
| Magentic | A manager model plans and replans | Open research. Hardest to predict and to pay for |

This module combines the first two. Microsoft Agent Framework has a builder for each of the five ([orchestrations](https://learn.microsoft.com/agent-framework/workflows/orchestrations/), page dated 2026-08-25).

**A rule or an approval?** A rule has a right answer, so write code: wind above 15 m/s means no climb. An approval needs judgment: is this visit worth the money this week? If you ask people to approve things that a rule could decide, they stop reading and click yes.

**Five things a safe approval needs.** You built all of them:

1. **It is bound to the content.** The code is a hash of the plan. If the plan changes, the approval no longer fits. This is checked at the yes and again before the action.
2. **The requester cannot approve.** This is called separation of duties.
3. **It expires.** Wind, stock and prices change.
4. **It is saved** with who and when, for the auditor.
5. **The action runs once**, even when somebody clicks twice or a retry happens. Here a primary key and one database transaction do it. For an outside system, send an idempotency key.

One thing is missing on purpose: `--by ben` is only a claim. In production the name comes from a signed-in token (module 11).

**Where the state lives while you wait.** An approval can take days, so never hold it in memory or in an open HTTP request.

| Option | Good for | Watch out |
|---|---|---|
| Your own table (this module; in Azure Cosmos DB or SQL) | A few clear steps | You write retries and timers |
| Agent Framework checkpoints | Agent workflows in Python or .NET | In Python, a checkpoint file can run code when it is loaded, so only load files that you wrote ([checkpoints](https://learn.microsoft.com/agent-framework/workflows/checkpoints), page dated 2026-12-18) |
| Durable Functions or a durable task host | Many steps, timers, retries, long waits | The steps are replayed after a stop, so the same input must always give the same order of steps |
| Logic Apps | Approval by email or Teams, little code | Harder to test |

**Agents trust each other too much.** The parts agent reads text that the diagnosis agent wrote, and that text came partly from documents. An injection in one document can travel through all agents. So give each agent only its tools, pass structured facts instead of free text where you can, and keep the hard rules outside.

**Old tutorials.** Foundry Agent Service had a visual feature called Workflows. Microsoft retired it on 1 December 2026 and points to Agent Framework ([agent overview](https://learn.microsoft.com/azure/foundry/agents/overview), page dated 2026-12-18). AutoGen, the older multi-agent framework, is archived; Agent Framework is its successor.

**Not deployed by this kit:** a workflow service. The code runs on your computer, and the database is one local file.

## More mistakes to avoid

- **Approval by chat message.** "Yes" to what? Bind it to the plan.
- **Keeping the wait in memory.** The container scales to zero and the plan is gone.
- **Retrying an action that is not safe to repeat**, such as ordering a part.
- **Giving every agent every tool**, so that a small mistake can do anything.

## Interview questions

1. When would you use several agents instead of one?
2. Design an approval step for an agent that can order parts.
3. The process crashes after the order is sent but before you save that. What happens?
4. Your team wants a "manager agent" that plans everything itself. What do you say?

<details>
<summary>Model answers</summary>

1. When there is a reason I can name: different permissions, parallel work, too many tools for one prompt, or separate owners. I first measure a single agent on the same test cases. If quality is equal, one agent is cheaper, faster and easier to debug. When the steps are known, code controls the order and agents only fill in the steps.
2. The agent can only propose. The proposal is saved with a hash, a price and an expiry time. Hard limits run first in code. A person who is not the requester, and who has the right role from their token, approves that hash. A separate component places the order with an idempotency key and records the result. The agent's own identity has no right to order.
3. If I only retry, I order twice. So I store the intent before the call, send an idempotency key that comes from the plan ID, and on restart ask the order system for that key. If the other system does not support keys, I need a check step or a person, because "exactly once" is not possible across two systems without help.
4. I ask what we cannot write down as steps. If we know the steps, a workflow is cheaper and we can test it. If the task is truly open, I accept a planning agent with limits on rounds, tokens and time, read-only tools, and an approval before any action. I also want an evaluation that compares it with the simple version.

</details>

## Exam skills

AI-103 (implement agent solutions), AZ-305 (design for reliability).
