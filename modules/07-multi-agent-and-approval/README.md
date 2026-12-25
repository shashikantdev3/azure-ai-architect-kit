# Module 07: Several agents and human approval

**You will build:** a maintenance visit plan written by three small agents, stopped by a hard safety rule when it must stop, and sent out only after a person approves exactly what they read.
**Time:** about 4 hours. **Cost:** Local for everything; one optional Pay-as-you-go task (under 0.10 USD). **Week:** 6.
**You know it worked when:** you can close the terminal between "plan" and "approve", nothing is lost, and a second "publish" changes nothing.
**Short on time?** Do tasks 07.1 and 07.2 (90 minutes). Approval matters more than the number of agents. You do not write code? Then read the reference answer instead of writing it.
**Certifications:** AI-103 (implement agent solutions), AZ-305 (design for reliability).
**Unknown word?** Look in the [glossary](../../docs/glossary.md).

## The idea in plain English

Module 06 had one agent that only reads. Now two things change: the job is bigger, and the result leads to a real action.

Think of planning a repair on a house. An electrician looks at the fault, a buyer checks the price of the parts, a safety officer checks the rules. Each knows one thing well. Then **you** read the plan and sign it. Nobody starts work on a phone call that might have been about a different plan.

This module has the same three parts:

1. **Specialists.** Small agents, each with one task and only the tools for that task.
2. **Hard rules.** Checks in normal code that no agent and no person can talk away, such as the wind limit for climbing.
3. **An approval.** A person decides. The decision is tied to the exact plan, and it is saved, so it can come two days later.

The plan is a **workflow**: the order of the steps is written in code. Only the work inside a step is done by an agent.

## What changes in Fernhollow Assist

New: `src/fernhollow/workflow.py` and `scripts/run_visit.py`. The specialists reuse the loop and the tools from module 06.

```mermaid
flowchart LR
    r([visit request]) --> d[diagnosis agent]
    d --> p[parts agent]
    d --> s[safety agent]
    p --> k{hard rules<br/>in code}
    s --> k
    k -->|wind above 15 m/s| b([blocked])
    k -->|ok| w[(waiting<br/>saved in a file)]
    w -->|a person, with the code<br/>of this exact plan| a{decision}
    a -->|rejected or too old| x([stop])
    a -->|approved| c[publish once]
```

## Tasks

### Task 07.1: Plan, approve, publish

**Cost:** Local | **Time:** 30 min

1. Ask for a visit. Three agents work, and the plan is saved. As in module 06, fixed rules play the model, so this needs no network.

   ```bash
   python scripts/run_visit.py plan T-07 --by ana
   ```

2. Close the terminal and open a new one. Run `python scripts/run_visit.py list`, then `show` with the visit ID. The plan ends with a line that contains a **code**.
3. Approve it as somebody else, with that code:

   ```bash
   python scripts/run_visit.py approve <visit-id> --by ben --code <code>
   python scripts/run_visit.py publish <visit-id>
   python scripts/run_visit.py publish <visit-id>
   ```

4. Now try to cheat. Plan another visit and approve it as `ana`. Then use a wrong code. Then plan a visit for `T-11`, where the wind is too strong, and try to approve that. A blocked plan shows no code, so use any eight letters.

**Check it worked:** the second `publish` prints `It was already in the calendar.` Each cheat prints `Refused:` with a reason that a user can understand.

### Task 07.2: Write the approval

**Cost:** Local | **Time:** 60 min

1. Open `modules/07-multi-agent-and-approval/starter/approval_starter.py` and write its three functions.
2. Run `pytest modules/07-multi-agent-and-approval/starter` until it passes. The reference answer is `solution.py`.
3. Read `decide` in `src/fernhollow/workflow.py`. It has four checks. For each one, write one sentence: what goes wrong without it?

<details>
<summary>Compare</summary>

- **Status is "waiting":** without it, somebody approves a visit that was rejected or blocked.
- **Not too old:** a yes from last week sends people up in this week's wind.
- **Not the requester:** one person alone can order anything.
- **The code matches:** the person says yes to a plan that they have not read.

`publish` checks the code and the age **again**, because days can pass between the yes and the action.

</details>

**Check it worked:** all 12 tests pass, and you have four sentences.

### Task 07.3: Break it halfway

**Cost:** Local | **Time:** 30 min

Real systems stop in the middle. Find out what happens here.

1. In `plan_visit`, add `raise RuntimeError("power cut")` just before `store.add(visit)`. Run `plan` again, then `list`. What is lost, and what did it cost?
2. Remove that line. In `VisitStore.publish`, add the same line between the two writes. Approve a visit, run `publish`, remove the line, run `publish` again.
3. Undo everything: `git restore src/fernhollow/workflow.py`.

**Check it worked:** you can explain why the first crash loses the plan and the agent calls, and why the second crash loses nothing. (Hint: `with self._db`.)

### Task 07.4: One agent or three?

**Cost:** Local + Pay-as-you-go | **Time:** 45 min

Several agents are only worth it if the result is better. Measure it. You need a real model: Azure after `azd up` (`--profile payg`), or your own computer after `docker compose up -d` (`--profile local`).

1. Run the visit with a real model: `python scripts/run_visit.py plan T-07 --by ana --profile payg`. The history shows the number of model calls.
2. Give the same job to the single agent from module 06: `python scripts/run_agent.py --profile payg "Plan a maintenance visit for T-07: diagnosis, parts with price and stock, safety rules."`
3. Compare both for T-07 and T-21: facts that are right, facts that are missing, number of model calls, seconds. Both scripts print the last two.

**Check it worked:** you have a small table and a decision: one agent or three for this job, and why.

### Task 07.5: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: when you split work over several agents, the difference between a hard rule and an approval, and why the approval contains a code.

**Check it worked:** all three points in about a minute, without notes.

## Architect depth

Optional on a first read.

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

## Common mistakes

- **Many agents because it looks advanced.** Measure one agent first.
- **Approval by chat message.** "Yes" to what? Bind it to the plan.
- **Asking for approval of everything.** People stop reading.
- **Putting a safety limit in a prompt.** The model can ignore a prompt. It cannot skip a check in code.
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

## Clean up

Delete `.visits.db`. If you used Azure: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). In [module 08](../08-mcp-and-a2a/README.md) you share the tools with other agents through an open standard.
