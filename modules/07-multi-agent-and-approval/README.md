# Module 07: Several agents and human approval

- **You will build:** a plan for a maintenance visit, written by three small agents. It goes out only after a person has said yes to exactly this plan.
- **Time:** about 2 hours. Little time? Do tasks 07.1 and 07.2 (90 minutes).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#agents-tests-and-operation-modules-06-to-10).
- **You do not write code?** This page is for people who do. Yours is [stop 2 of the route without code](../without-code.md#stop-2-a-person-says-yes). It has the same exercise as task 07.1.

## The idea in plain English

The agent of module 06 only reads. Now something happens in the real world: two technicians drive to turbine T-07 and climb it.

Ana plans the visit. Three things must be clear first: what is broken, whether the part is in stock, and which safety rules apply. Three small agents find that out. Then Ben reads the plan and signs it. Not Ana, because nobody should approve their own request. And if the plan changes after Ben has read it, his yes no longer counts.

So this module has three parts:

1. **Specialists.** Small agents, each with one task and only the tools for that task.
2. **Hard rules.** Checks in normal code, such as the wind limit for climbing. No agent decides about them, and no person can approve a plan that breaks one.
3. **An approval.** A person decides. The decision is tied to the exact plan, and it is saved, so it can come two days later.

The plan is a **workflow**: the order of the steps is written in code. Only the work inside a step is done by an agent.

## What changes in Fernhollow Assist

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

1. Ask for a visit. Three agents work, and the plan is saved. As in module 06, fixed rules play the model.

   ```bash
   python scripts/run_visit.py plan T-07 --by ana
   ```

   The first line shows the number of the visit, such as `V-5438b2`. The last lines contain a **code** of eight characters.
2. Two days pass. Close the terminal, open a new one, and switch on the environment again (`.venv\Scripts\activate`). The plan is still there:

   ```bash
   python scripts/run_visit.py list
   ```

3. Approve it as somebody else. In this exercise you play both people: `--by ben` is only a name that you type. A real app takes the name from the sign-in. Put your own number and code in place of the two examples:

   ```bash
   python scripts/run_visit.py approve V-5438b2 --by ben --code f083e074
   python scripts/run_visit.py publish V-5438b2
   python scripts/run_visit.py publish V-5438b2
   ```

   The last line is there twice on purpose.

4. Now try to cheat, in four ways:
   - Plan another visit and approve it as `ana`.
   - Approve it as `ben`, with a wrong code.
   - Approve it correctly, then change the plan with `python scripts/run_visit.py note V-5438b2 --by ana "Bring two more people"`, and publish it.
   - Plan a visit for `T-11`, where the wind is too strong, and approve that. A blocked plan shows no code, so use any eight letters.

**Check it worked:** the second `publish` prints `It was already in the calendar.` Each cheat prints `Refused:` with a reason that a user can understand.

### Task 07.2: Write the approval

**Cost:** Local | **Time:** 60 min

1. Open `modules/07-multi-agent-and-approval/starter/approval_starter.py` and write its three functions.
2. Run `pytest modules/07-multi-agent-and-approval/starter -x` until all tests pass. The reference answer is `solution.py`.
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

1. Open `src/fernhollow/workflow.py`. In `plan_visit`, add `raise RuntimeError("power cut")` just before `store.add(visit)`. Run `plan` again, then `list`. What is lost, and what did it cost?
2. Remove that line. In `VisitStore.publish`, add the same line just before `entry = ...`. That is between the two writes: the visit is marked as published, but it is not in the calendar yet. Approve a visit, run `publish`, remove the line, run `publish` again.
3. Undo everything: `git restore src/fernhollow/workflow.py`. (No Git? Take the file out of the ZIP again.)

<details>
<summary>Compare</summary>

- **First crash:** the plan was not saved yet, so it is gone. With a real model you would have paid for all its calls.
- **Second crash:** nothing is lost. The two writes stand together below `with self._db`. That means: the database keeps both or none. Here it kept none, so the visit is still approved, and the next `publish` works.

</details>

**Check it worked:** after the second crash, `publish` still puts the visit in the calendar, once.

## Check yourself

1. Ben has said yes. Then somebody changes the plan. May it go out?
2. The wind is 17 m/s, and the head of the department wants to approve the climb anyway. What happens?
3. When are three agents better than one?

<details>
<summary>Answers</summary>

1. No. Ben's code belongs to the old plan, so his yes no longer counts.
2. Nothing. The plan is blocked before anybody can approve it. A hard rule comes first.
3. When you have measured it. Three agents mean more calls, more cost and more places for errors.

</details>

## Common mistakes

- **Many agents because it looks advanced.** Measure one agent first.
- **Asking for approval of everything.** People stop reading.
- **Putting a safety limit in a prompt.** The model can ignore a prompt. It cannot skip a check in code.

## Clean up

Delete the file `.visits.db`. It holds your visits.

## Next

- **Go on:** in [module 08](../08-mcp-and-a2a/README.md) you share the tools with other agents. If you took the [short way with some Python](../README.md#choose-your-way), go to [module 09](../09-evaluation-and-safety/README.md).
- **With Azure or a real model:** [are three agents better than one?](real-model.md) You measure it.
- **For your second visit:** the [architect page](architect-depth.md), about when you need several agents at all.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
