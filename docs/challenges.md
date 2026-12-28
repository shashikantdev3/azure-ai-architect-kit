# Challenges

A task has an answer in the kit. A challenge has none. You build something new in your own copy (a **fork**), and send it as a pull request. After the review it becomes part of the kit.

## Start with one of these

All ten run on your computer and cost nothing. Choose by what you like to do.

| Challenge | You build | Size | You need |
|---|---|---|---|
| [C00.2](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/00-setup-and-cost-safety/CHALLENGES.md#c002-open-in-github-codespaces) | A setup file, so that the kit starts in the browser (GitHub Codespaces) and nobody has to install Python | Small | no Python |
| [C05.5](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/05-advanced-rag/CHALLENGES.md#c055-tagged-hard-questions-and-per-type-metrics) | Each test question gets a type, and each type gets its own score | Medium | some Python |
| [C06.3](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/06-tools-and-agents/CHALLENGES.md#c063-a-budget-for-every-run) | The agent stops when it has used too much time or too many tokens | Small | Python |
| [C08.2](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/08-mcp-and-a2a/CHALLENGES.md#c082-rate-limit-and-audit-log) | The tool server limits each caller, and keeps a list of who called what | Medium | Python |
| [C15.2](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/CHALLENGES.md#c152-close-the-gaps-of-the-failure-drill) | Today the app tells technicians something false when the search fails. You make it say what is really wrong | Medium | Python |
| [C14.3](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/14-data-for-ai/CHALLENGES.md#c143-compare-the-index-with-its-source-and-repair-it) | A script that finds pieces in the index that no document has any more | Medium | Python |
| [C16.3](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/16-bridge-to-low-code/CHALLENGES.md#c163-retire-a-tool-without-breaking-anybody) | A tool gets a new name, and no agent of the other team breaks | Medium | Python |
| [C07.2](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/07-multi-agent-and-approval/CHALLENGES.md#c072-approval-in-the-web-page) | A web page where a person reads the plan and says yes or no | Large | Python and a little HTML |
| [C01.2](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/01-foundry-and-models/CHALLENGES.md#c012-capacity-and-cost-plan-for-2000-technicians) | A cost plan for 2,000 technicians, with a source for each price | Medium | no code, some arithmetic |
| [C15.1](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/modules/15-architecture-practice/CHALLENGES.md#c151-aks-or-container-apps-at-50-services) | A written decision: one large container platform (AKS), or stay with the simple one? | Large | no code, some Azure |

**Small** is about half a day, **medium** one or two days, **large** three days or more. This is our guess. Nobody has measured it.

The page of a challenge shows two other marks, difficulty and level. For these ten you can ignore them. The kit also has a .NET version of the app: if your change belongs there too, you may leave that part to somebody else and say so in the pull request.

## How it works

1. Open the challenge. Each one says under **Done when** what the result must do. That is what the review checks.
2. Look at the [open pull requests](https://github.com/shashikantdev3/azure-ai-architect-kit/pulls). Is somebody working on it already? Then take another one.
3. Tell the others: open an issue with the form [Claim a challenge](https://github.com/shashikantdev3/azure-ai-architect-kit/issues/new/choose).
4. Build it, and send it. [CONTRIBUTING.md](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/CONTRIBUTING.md) shows each step.

## Want something else?

**[All 77 challenges](all-challenges.md)**, sorted by module. Each has two marks:

- **Difficulty** (Starter, Intermediate, Advanced): how hard it is to build.
- **Level** (Architect, Senior, Principal): how many people your decision affects. These are three job titles, and **Architect is the first of them**: one app. Senior means one app over years, with its costs and risks. Principal means rules for many teams. More in [role levels](role-levels.md).

Many of them need Azure and cost money. The words in the column "Cost" are explained in [costs](costs.md).
