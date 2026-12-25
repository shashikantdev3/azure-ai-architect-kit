# Enterprise AI platform (module 15, Principal level)

**You will build:** the design and the business case for one AI platform that many teams share.
**Time:** about 10 hours, in eight parts. **Cost:** Local. **Do first:** modules 11, 12, 13 and the main page of [module 15](README.md).
**You know it worked when:** you have eight short documents, and a two-page paper that a management team could decide on.

## The situation

Fernhollow Assist is a success. Now warranty, parts and the training academy each want an assistant. Nobody planned this. Without a plan there will be four gateways, four ways to test, four security reviews and one bill that nobody can explain.

The other extreme is just as bad: a central team that must approve everything becomes a queue. **The question of this page is: what do we share, and what does each team decide?**

A useful first answer:

| Share it | Leave it to the team |
|---|---|
| Network, identity, logs | The use case and its users |
| The gateway, model access and quota | Prompts, documents, search settings |
| The minimum for testing and safety | Their golden set and their quality bar above the minimum |
| The cost report | How they spend their budget |

Each part below has the question, what you should know, a sensible start, and what you write. Aim for one page each.

## E1: The ground

**Question:** which subscriptions, networks and rules exist before the first team arrives?

- AI needs no special landing zone. Use the normal one, with a few extra rules.
- Give each team its own subscription for test and for production. Limits, costs and rights are then separate by nature. Creating them by a standard, automated request is called **subscription vending**.
- Microsoft offers a finished example, [Azure AI Landing Zones](https://github.com/Azure/AI-Landing-Zones). Read it for ideas. It is large, and its own page says that it can use preview features.

**Start with:** one shared subscription for the gateway, one per team and stage, and five rules in audit mode: approved models only, keys off, no public access in production, allowed regions, logs on.

**You write:** a drawing and a table of rules. For each rule: why, audit or deny, and who grants an exception.

## E2: The shared gateway

**Question:** how do all teams reach the models? Module 12 has the technique; this is the operating side.

- The gateway is now in the path of every AI answer. It needs its own availability target, two people who understand it, and a way to test changes.
- Decide what happens when it is down. "Teams may go around it" is a decision with consequences for cost and safety.
- Limits need two numbers per team: a normal rate and a monthly amount.

**Start with:** one gateway, sign-in with Entra ID, a limit per team, no semantic cache.

**You write:** a drawing, the limits for four teams, and the plan for an outage.

## E3: How a team gets a model

**Question:** how many days pass between "we have an idea" and "it runs in test"?

- If the official way takes six weeks, teams use a private credit card, and nobody controls that.
- An approved list is short: two or three chat models, one embedding model. For each: purpose, price, retirement date, owner.
- Quota is a shared pot. Say who gets more when two teams ask.

**Start with:** a form with eight questions, a sandbox on the same day, production after the release gate.

**You write:** the one-page "How to get a model" for teams, and the runbook behind it.

## E4: Who may say no

**Question:** which use cases need a closer look, and from whom?

| Tier | Example at Fernhollow | Before it goes live |
|---|---|---|
| **Low** | Summaries of internal meetings | A checklist by the team |
| **Medium** | Fernhollow Assist: answers from manuals | Golden set, attack tests, one independent reviewer |
| **High** | Anything that acts on people, money or a turbine | All of the above, a person approves each action, legal and privacy review |

- The tier follows the possible harm, not the size of the model.
- Laws can add duties. The EU AI Act has its own risk classes. Ask your legal team; this kit gives no legal advice.
- Keep a list of all models, agents and data sources, with an owner. Foundry can show agents across projects (fleet view, preview on 2026-12-16).

**You write:** your table of tiers, the intake form, and the name of the role that decides in a dispute.

## E5: Who pays

**Question:** how does a team see what it costs, and does it get a bill?

- **Showback:** each team sees its cost. **Chargeback:** each team pays it. Start with showback. A bill that teams do not trust causes arguments for months.
- Token costs per team come from the gateway. Shared costs, such as the gateway itself, need a rule: equal parts, or by use.
- A total says little. **Cost per result** does: per solved fault, per handled claim.

**Start with:** a monthly page per team with three lines: tokens, shared part, cost per result.

**You write:** the report with example numbers for four teams, and what happens at 80% and 100% of the budget.

## E6: Models come and go

**Question:** what is the plan when a model that four teams use retires?

- Every model has an end date. Treat the change as normal work, twice a year.
- Two model families are a sensible minimum. More means more testing, not more safety.
- Independence comes from your golden sets and from a gateway with stable names. It does not come from a sentence in a contract.

**Start with:** a calendar with a warning six months ahead, and a rule: no change without the evaluation of module 13.

**You write:** one page of strategy and the runbook for a retirement.

## E7: Build or buy

**Question:** which of the four assistants should not be built with code at all?

| Way | Good when | Watch |
|---|---|---|
| **Buy a finished product** | Everybody has the same need, such as meeting notes | Little control over quality and data |
| **Microsoft Copilot Studio** (low-code) | The business team owns the conversation, and the data is in Microsoft 365 | Cost per action, limits for special cases ([module 16](../16-bridge-to-low-code/README.md)) |
| **Code on Foundry** | Special search, strict tests, or your own product | You need developers for years, not months |

**You write:** the table applied to the four assistants, with cost over three years, including people.

## E8: The paper for the management team

**Question:** what should they decide, today?

Two pages, in this order:

1. **The decision** you ask for, in one sentence.
2. The problem, in money and risk.
3. Three options, one of them "do nothing", with cost and risk.
4. Your recommendation, and what it needs: people, budget, a mandate.
5. How we know after 90 days whether it works.

Leave out service names. If the paper needs the words "private endpoint", it is written for the wrong reader.

**You write:** the paper, and practise a ten-minute talk. The [Principal capstone](../../docs/capstone.md) uses both.

## Next

Turn one part into something that works: challenges C15.3 and C15.4 in [CHALLENGES.md](CHALLENGES.md), or C12.4 for the bill.
