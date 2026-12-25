# All modules

Every module has the same shape: the idea in plain words, a drawing, then tasks. Each task names its time and cost and says how you know that it worked.

- **Little time?** The top of each page names the tasks that matter most.
- **No Azure?** Do the tasks marked **Local**. They run on your computer and cost nothing.

## Choose your way

| You | Take this | Time |
|---|---|---|
| do not write code | [The route without code](without-code.md) | 2 hours |
| know some Python | [06](06-tools-and-agents/README.md) and [07](07-multi-agent-and-approval/README.md) on the first day, [09](09-evaluation-and-safety/README.md) and [10](10-observability/README.md) on the second. In each one, the two tasks named at the top | 5 hours |
| want to know how the answers are found | 01 to 05, in this order | about 20 hours |
| want everything | 00 to 16, in this order | 2 to 5 hours for each module |

## The list

| # | Module | You build | Time | Cost |
|---|---|---|---|---|
| 00 | [Setup and cost safety](00-setup-and-cost-safety/README.md) | The app on your computer, and a habit of deleting what you do not use | 30 min, in Azure 90 min more | Local / Free tier |
| 01 | [Models and how to choose one](01-foundry-and-models/README.md) | A choice with numbers: quality, speed, cost, quota | 4 h | Local + Pay-as-you-go |
| 02 | [Prompts and structured outputs](02-prompts-and-structured-outputs/README.md) | Answers in a strict format, and code that survives a bad one | 4 h | Local + Pay-as-you-go |
| 03 | [Embeddings and vector search](03-embeddings-and-vector-search/README.md) | Three kinds of search by hand, and which one wins when | 4 h | Local + Free tier |
| 04 | [Answers from your documents (RAG)](04-rag-pipeline/README.md) | The whole way from a manual to an answer with its source | 4 h | Local + Pay-as-you-go |
| 05 | [Better search, measured](05-advanced-rag/README.md) | Scores for search, a list of what fails and why, a gate for releases | 5 h | Local + Free tier |
| 06 | [Tools and single agents](06-tools-and-agents/README.md) | An agent that looks things up before it answers | 2 h | Local |
| 07 | [Several agents and human approval](07-multi-agent-and-approval/README.md) | A visit plan by three agents that waits for a person | 2 h | Local |
| 08 | [MCP and A2A](08-mcp-and-a2a/README.md) | Tools that any agent can use, with a check at the door | 2 h | Local |
| 09 | [Evaluation, safety, red teaming](09-evaluation-and-safety/README.md) | Three measurements for a release, and a shield against attacks | 2.5 h | Local + Pay-as-you-go |
| 10 | [Observability and tracing](10-observability/README.md) | A look inside each question, and a budget for errors | 2 h | Local + Pay-as-you-go |
| 11 | Identity and security | In work | | Secure |
| 12 | AI gateway and cost control | In work | | Pay-as-you-go |
| 13 | Releases and automation (LLMOps) | In work | | Pay-as-you-go |
| 14 | Data for AI | In work | | Free tier |
| 15 | [Architecture practice](15-architecture-practice/README.md) | A review and a written decision. An outline for now | 6 h | Local |
| 16 | Bridge to low-code | In work | | Needs licence |

**Local** costs nothing. What the other words cost is in [costs](../docs/costs.md). Which modules work with which kind of Azure account is in [choose your setup](../docs/choose-your-setup.md#which-modules-each-path-supports).

## After a module

- [Challenges](../docs/challenges.md): bigger tasks without a given answer. You build one and send it as a pull request. Each is marked Architect, Senior or Principal; [role levels](../docs/role-levels.md) says what that means.
- [Capstone](../docs/capstone.md): the final project, in three sizes.
- [Interview prep](../docs/interview-prep.md): questions and short answers.

## Exams

The modules fit these Microsoft exams: AI-103 (AI apps and agents), AI-500 (multi-agent solutions), AZ-305 (Azure architecture) and AB-100 (agentic business solutions). Each module says which skills it covers. You need none of them to start. AI-102 and AI-900 ended on 30 June 2026. Sources: [research notes](../docs/research-notes.md).
