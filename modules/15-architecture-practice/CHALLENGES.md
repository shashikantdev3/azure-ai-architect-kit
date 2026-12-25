# Module 15 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C15.1: AKS or Container Apps at 50 services

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Fernhollow grows from one service to 50, with 50,000 users. Two camps fight about Kubernetes.

**Done when:**

- An ADR compares at least three options, with "stay as we are" among them.
- A cost model for 50,000 users covers compute, models, search and people, at normal load and at five times the load. Every price has a source and a date.
- The three assumptions that change the result most are named, and you show by how much.
- The ADR says at which measurable point the decision should be made again.

### C15.2: Close the gaps of the failure drill

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

The drill of Task 15.2 shows a misleading "Could not reach the API" for two failures and a dangerous "I don't know" for an empty index.

**Done when:**

- All scenarios give the user a clear message and the right status code.
- An empty index is noticed and is never reported as "not covered".
- The total waiting time has an upper limit that you chose and explained.
- A new scenario "search is slow" exists.
- The tests cover all of it, and the .NET version behaves the same or has an issue that says what is missing.

**Hints:** begin with `scripts/failure_drill.py` and `src/api/app/main.py`. The .NET version may be left to somebody else: open an issue for it.

### C15.3: Azure Policy rules for every AI workload

**Cost:** Free tier + Needs admin | **Difficulty:** Advanced | **Level:** Principal

Write a set of Azure Policy rules for AI workloads (a **policy initiative**) and test it against this kit.

**Done when:** the initiative is Bicep code with at least five rules, built-in ones where they exist; it runs in audit mode in a training subscription; you show which profiles of this kit break which rule; each rule has a reason, an owner and a way to ask for an exception; a second person can switch it to deny with one parameter.

### C15.4: A decision paper for management

**Cost:** Local | **Difficulty:** Advanced | **Level:** Principal

Write part E8 of the [enterprise AI platform](enterprise-platform.md) for the four assistants of the capstone.

**Done when:** two pages follow the order in E8; the numbers come from your own cost model with sources; somebody who does not work in IT reads it and can say what they should decide and what it costs; you changed the paper after that talk and list what you changed; a ten-minute version exists, and it was scored with the rubric of the capstone.
