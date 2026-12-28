# Module 13 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C13.1: A release check with a real model

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Today CI checks the evaluation with the stub model. Add a gate that uses the real one and blocks the merge when the hit rate drops.

**Done when:**

- A workflow runs the golden set against a real deployment and compares it with a stored baseline.
- It signs in with OIDC; no key is stored, and pull requests from forks cannot start it.
- You measured the normal spread with at least five runs, and the tolerance is based on it.
- A pull request with a deliberately bad prompt is blocked; a harmless one passes. Both runs are linked.
- The cost of one run and of a normal month is written down, and a limit stops runaway use.

### C13.2: Blue-green release with a way back

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Release a new version of the API next to the old one and switch without downtime.

**Done when:** two revisions run with labels; the new one is tested at its own address before any user sees it; traffic moves in steps with a check between them; you go back in under one minute and show the log; the index has a plan of its own for a change of format; the runbook fits on one page.

### C13.3: Swap one Bicep file for a verified module

**Cost:** Free tier | **Difficulty:** Intermediate | **Level:** Architect

This kit writes its own Bicep ([ADR 0006](../../docs/architecture/adr/0006-plain-bicep-with-azd.md)). Azure Verified Modules are maintained by Microsoft. Find out which one is better for a real team.

**Done when:** one file of `infra/modules` is replaced by a verified module with an exact version; `bicep build` and `lint` are clean; a what-if against a deployed environment shows no unwanted change, and you list the ones it shows; an ADR compares lines of code, control, updates and readability for a beginner; you say for which parts you would use it.

### C13.4: The release process for twenty AI apps

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Fernhollow has twenty AI apps and twenty ways to release them.

**Done when:** one document describes the required steps for low, medium and high risk apps; it says which gates are automatic and which need a person, and who; shared pipeline parts have an owner and versions; it measures how often, how fast and how badly releases go; it has a rule for emergencies; you checked it against Fernhollow Assist and listed what is missing.
