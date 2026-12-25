# All modules

All modules work on one app, **Fernhollow Assist**. It answers questions of technicians from the manuals of a wind power company that we made up.

Every module has the same shape: the idea in plain words, a drawing, then tasks. Each task names its time and cost, and says how you know that it worked.

## Choose your way

Not sure? Take the second row.

| You | Take this | Time |
|---|---|---|
| do not write code | [The route without code](without-code.md) | 2 hours |
| know some Python, and want to see agents | [06](06-tools-and-agents/README.md) and [07](07-multi-agent-and-approval/README.md) on the first day, [09](09-evaluation-and-safety/README.md) and [10](10-observability/README.md) on the second. In each one, the two tasks named at the top | 5 hours |
| know some Python, and want to know how the answers are found | [04](04-rag-pipeline/README.md), then [03](03-embeddings-and-vector-search/README.md), then [05](05-advanced-rag/README.md) | 6.5 hours |
| want everything | 00 to 10, in this order | about 21 hours |

## The list

The time is for the tasks on your computer. They cost nothing.

| # | Module | You build | Time |
|---|---|---|---|
| 00 | [Setup and cost safety](00-setup-and-cost-safety/README.md) | The app on your computer | 30 min |
| 01 | [Models and how to choose one](01-foundry-and-models/README.md) | A calculator that finds the cheapest model that is good enough | 2 h |
| 02 | [Prompts and structured outputs](02-prompts-and-structured-outputs/README.md) | Answers that a program can read, and code that survives a bad one | 2.5 h |
| 03 | [Embeddings and vector search](03-embeddings-and-vector-search/README.md) | A search by meaning, joined with a search by words | 2 h |
| 04 | [Answers from your documents (RAG)](04-rag-pipeline/README.md) | The way from a manual to an answer with its source | 2 h |
| 05 | [Better search, measured](05-advanced-rag/README.md) | Scores for a search, and a check that stops a worse version | 2.5 h |
| 06 | [Tools and single agents](06-tools-and-agents/README.md) | An agent that looks things up before it answers | 2 h |
| 07 | [Several agents and human approval](07-multi-agent-and-approval/README.md) | A plan by three agents that waits for a person | 2 h |
| 08 | [MCP and A2A](08-mcp-and-a2a/README.md) | Tools that any agent can use, with a check at the door | 2 h |
| 09 | [Evaluation, safety, red teaming](09-evaluation-and-safety/README.md) | Three measurements before a release, and attacks on your own app | 2.5 h |
| 10 | [Observability and tracing](10-observability/README.md) | A look inside each question, and a budget for errors | 2 h |
| 11 | Identity and security | In work | |
| 12 | AI gateway and cost control | In work | |
| 13 | Releases and automation (LLMOps) | In work | |
| 14 | Data for AI | In work | |
| 15 | [Architecture practice](15-architecture-practice/README.md) | A review and a written decision. An outline for now | 6 h |
| 16 | Bridge to low-code | In work | |

**Want to use Azure or a real AI model?** Most modules have an optional second part for that. The link is at the end of the module. Nobody has tried these second parts yet: they are written from Microsoft's documentation. Which ones work with your kind of Azure account is in [choose your setup](../docs/choose-your-setup.md#which-modules-each-path-supports), and what they cost is in [costs](../docs/costs.md).

**Want more depth?** Most modules also have an architect page: limits, prices, sources and interview questions. You can finish the module without it.

## After a module

- [Challenges](../docs/challenges.md): bigger tasks without a given answer. You build one and send it as a pull request.
- [Capstone](../docs/capstone.md): the final project, in three sizes.
- [Interview prep](../docs/interview-prep.md): questions and short answers.
- [Microsoft exams](../docs/interview-prep.md#microsoft-exams): which ones fit these modules. You need none.
