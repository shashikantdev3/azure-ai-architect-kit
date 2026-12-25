# Role levels: AI architect, senior, principal

The kit trains three levels of the same job. They differ in **how far a decision reaches**, not only in how hard the technology is:

- **AI architect:** owns the design of one AI solution and can defend every part of it.
- **Senior AI architect:** owns quality, cost and risk across a solution's life, and chooses between real options with evidence.
- **Principal AI architect:** sets the standards, platforms and strategy that many teams build on, and convinces executives to fund them.

Every challenge carries a **Level** tag (Architect, Senior or Principal) next to its difficulty. Difficulty says how hard it is to build. Level says which kind of judgment it proves. A Starter challenge can be Principal level (writing a one-page standard is not hard to type, but hard to get right).

Use this page to choose challenges, to plan the [capstone](capstone.md), and to prepare for [interviews](interview-prep.md).

## The ladder at a glance

| | AI architect | Senior AI architect | Principal AI architect |
|---|---|---|---|
| **Scope** | One solution, one team | One solution through its whole life, or a few related ones | Many teams, a platform, a portfolio |
| **Typical question** | "How do we build this well?" | "Which option, and how do we know it worked?" | "What should every team do, and why should we pay for it?" |
| **Owns** | The design, the ADRs, the diagram, a working deployment | Evaluation, SLOs, cost model, threat model, release gates | Reference architectures, guardrails, gateway and landing zone, model and vendor strategy, FinOps |
| **Main evidence** | A change that works, with an ADR | Before and after numbers that changed a decision | A standard or strategy paper other teams adopted |
| **Failure they prevent** | A design that does not work | A design that works in the demo and fails in production | Ten teams solving the same problem ten ways, and an AI bill nobody can explain |

## AI architect

**You decide and own:**

- The design of one AI solution end to end: retrieval, model, prompt contract, hosting, identity, networking profile.
- Model and deployment choice for that solution, with a written reason (module 01).
- The prompt contract and output format, including how failure looks (module 02).
- ADRs for the decisions you made, a current diagram, and a clean teardown.
- That the solution uses managed identity and no keys, and that the cost label of each part is known.

**Evidence that proves it:**

| Evidence | Where in the kit |
|---|---|
| Deployed and torn down the reference solution on your chosen path | Module 00 tasks |
| Followed one question through the code and explained it to somebody | Task 04.1 |
| Chose a model with numbers, not habit | Module 01 tasks, challenge C01.1 |
| Built a structured output with a schema and a fallback | Module 02, challenge C02.1 |
| At least two merged Architect-level challenges | Any module |
| One ADR in your own words | Any challenge that changes a decision; format in [docs/architecture/adr](architecture/adr/0001-container-apps-for-the-api.md) |

**What an interview at this level probes:**

- Can you draw the solution and walk one request through it, naming every Azure service and why it is there?
- Why RAG here, and not fine-tuning or a long prompt?
- How does the app authenticate to the model and the index without keys?
- What happens when the model returns something you did not expect?
- What does it cost per month idle and per 1,000 questions?

## Senior AI architect

**You decide and own:**

- **Quality as a number:** the golden set, the metrics, the threshold that blocks a release, and who looks at failures.
- **Trade-offs with evidence:** vector vs hybrid vs semantic, small vs large model, Standard vs Provisioned, measured on the same eval.
- **Cost model:** cost per question and per month at expected load, the quota you need, and what happens at 10 times the load.
- **Risk:** the threat model (including prompt injection and data leakage), the failure modes and their mitigations, HA/DR targets.
- **Operations:** SLOs for latency and availability, telemetry, retries and fallbacks, what the on-call person sees.
- **Change:** how a prompt or model change is tested and rolled out, and how it is rolled back.

**Evidence that proves it:**

| Evidence | Where in the kit |
|---|---|
| A change justified by before and after eval results on the same profile | C04.2, C04.3, C01.2, C02.2, C03.3, C05.1, C05.3 |
| A cost model for a stated load, checked against the Retail Prices API | C01.2, [docs/costs.md](costs.md) |
| A threat model delta for a change you made | C04.7, C02.3, [threat model](architecture/threat-model.md) |
| An agreement between a low-code team and yours: identity, limits, cost, ownership, release | Task 16.4, C16.1 |
| A release gate that would have blocked a bad change | C02.2, Task 05.3, Tasks 13.1 to 13.3 |
| Reviewed another learner's pull request using [REVIEWING.md](maintainers/REVIEWING.md), with must-fix and suggestion comments | Any open PR |
| The capstone at Senior tier | [capstone.md](capstone.md) |

**What an interview at this level probes:**

- Your RAG answers got worse after a model upgrade. How do you find out why, and how would you have caught it before release?
- Show me the numbers behind your model choice. What would make you change it?
- Estimate tokens, quota and monthly cost for 2,000 users asking 10 questions a day.
- Walk me through your threat model. Which risk did you accept, and why?
- What is your p95 latency budget, and where does the time go?

## Principal AI architect

**You decide and own:**

- **Standards many teams follow:** reference architectures, a prompt and output contract standard, an evaluation standard, an ADR practice.
- **The platform:** the AI landing zone, a shared AI gateway, how teams get model access and quota, and which guardrails are enforced centrally.
- **Portfolio governance:** which use cases get built, risk tiers, Responsible AI review, model and data inventory.
- **FinOps:** chargeback or showback per team, budgets, capacity strategy (pay-as-you-go vs PTU vs batch), and the unit cost of AI per business outcome.
- **Model and vendor strategy:** how many model families, how to avoid lock-in, when to adopt a new model, what happens when a model retires.
- **Build vs buy:** low-code (Copilot Studio), pro-code (this kit), or a SaaS product, decided per use case with clear criteria.
- **Executive communication:** a strategy paper or decision memo that gets a budget approved or a risky idea stopped.

**Evidence that proves it:**

| Evidence | Where in the kit |
|---|---|
| A standard written for other teams, adopted in the kit (for example the model selection standard or the prompt contract standard) | C01.3, C02.3, C03.4, C05.4 |
| A platform design: gateway, landing zone, multi-team model access | Module 12, C16.4, [enterprise AI platform](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/enterprise-platform.md) in module 15 |
| A model lifecycle plan that survives a retirement date | C01.3, C03.4 (embedding models) |
| A chargeback design with real numbers per team | Task 12.2, C12.4, capstone Principal tier |
| A two-page strategy paper for executives, with options, cost and risk | [capstone.md](capstone.md) Principal tier |
| Led a design review of someone else's capstone using the rubric | [capstone.md](capstone.md) |

**What an interview at this level probes:**

- Thirty teams want generative AI next quarter. What do you build centrally, what do you leave to teams, and what do you forbid?
- The model your platform standardised on retires in nine months. What is your plan, and what did you put in place a year ago so it is not a crisis?
- The CFO asks why the AI bill tripled. How do you answer, and what would you change?
- When do you choose Copilot Studio, a pro-code solution or a SaaS product? Give criteria, not examples.
- Explain your AI platform strategy to the executive committee in five minutes.

## How to use the levels

1. **Pick your target level** honestly. Most people starting this kit are aiming at Architect or Senior.
2. **Collect evidence as you go:** link each merged challenge, ADR and review in your fork's README or a personal notes file.
3. **Stretch one level up once per month:** one challenge above your current level, reviewed by someone at that level if you can.
4. **Finish with the capstone** at your target tier, and ask for a design review using the rubric.

## How maintainers tag a challenge

| Tag it | When the "done when" mainly proves... |
|---|---|
| **Architect** | A working feature with a clear design and an ADR for one solution. |
| **Senior** | A choice between options backed by eval, cost or latency numbers; or a risk, SLO or release process owned end to end. |
| **Principal** | A standard, platform, policy or strategy meant for many teams, with adoption, cost and governance thought through. |

Each published module offers at least one Senior and one Principal challenge.
