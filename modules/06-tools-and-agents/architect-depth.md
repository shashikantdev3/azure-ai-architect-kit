# Module 06, architect depth: Tools and single agents

For your second visit, after the tasks in [module 06](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

**In the code:** the tools are in `src/fernhollow/technician.py`, the loop is in `src/fernhollow/agent.py`, and the made-up turbines and parts are in `data/fleet`.

**Use an agent last, not first.** If you can write the steps down, write code. Agents cost more, take longer and can surprise you. Microsoft gives the same advice in the [Agent Framework overview](https://learn.microsoft.com/agent-framework/overview/) (page dated 2026-10-28).

**Four ways to run the same loop:**

| | This module's loop | Microsoft Agent Framework | Foundry prompt agent | Foundry hosted agent |
|---|---|---|---|---|
| What it is | About 100 lines of Python | Open-source SDK, Python and .NET | Agent defined in Foundry; the service runs the loop | Your container, run by Foundry |
| You own | Everything | Hosting, limits, state | Instructions and tool code | The code in the container |
| Good for | Learning; full control | Most custom agents | Fast start, little code | Any framework, managed hosting |
| Extra price | None | None | None for the agent; you pay tokens and tools | Per vCPU-hour and GiB-hour |
| Watch out | You must write state, streaming and approval | **Tools run without approval by default** | A run expires after 10 minutes | Idle time is billed until the session is suspended |

**What the framework does when you set nothing.** Tried on a laptop on 25 December 2026 with `agent-framework-core` 1.28.0, `agent-framework-openai` 1.19.0 and a stand-in for the model:

- A tool that creates a work order ran at once. Nobody was asked.
- With approval switched on, the tool waited. One yes counted once, and only in the session that had asked.
- A tool that never finishes ran 40 times before the framework stopped. Set your own limit.

**Names.** Microsoft Agent Framework is the successor of Semantic Kernel and AutoGen: code must be migrated, it is not only a new name. Foundry Agent Service was first called Azure AI Agent Service. The older Assistants API was retired on 26 August 2026. More in [old and new names](../../docs/service-names.md).

**Design tools like a public API.**

- Few tools with clear names beat many similar ones. The API limit is 128 tools for each request, but quality drops long before that ([quotas](https://learn.microsoft.com/azure/foundry/openai/quotas-limits), page dated 2026-08-20).
- Treat arguments as untrusted input. The model can write anything. Check types, patterns and lengths in code, and look up rights for the **signed-in user**, never for a user ID that the model wrote.
- Separate reading from writing. In this kit a tool with `writes=True` does not run unless a person approves it.
- Make write tools safe to repeat. The same request can arrive twice. Give each one a number, and ignore a number that you have already seen (an **idempotency key**, module 07).
- Return short, structured results. A result of 6,000 characters is paid for again in every later step.

**Strict mode.** With `"strict": true` the model always follows your schema. It has limits: every field must be `required`, `pattern` is not supported, and the model cannot ask for several tools at once ([structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs), page dated 2026-08-24). So checks in your code are still needed.

**Chat Completions or Responses?** The Foundry v1 endpoint supports both. This kit uses Chat Completions because the same code runs against Ollama. Microsoft recommends the Responses API for Azure OpenAI models: it can keep the conversation on the server (30 days by default, so check your data rules) and it supports remote MCP tools ([function calling](https://learn.microsoft.com/azure/foundry/openai/how-to/function-calling), page dated 2026-08-25).

**Cost grows with steps.** Step 1 sends 1,000 tokens, step 2 sends those again plus the result, and so on. A run with six steps can cost ten times one RAG answer. Set a step limit and a token budget, and log both.

**Frameworks are dependencies too.** On 17 November 2026 somebody uploaded two bad versions of `agent-framework` (1.26.1 and 1.26.2) to PyPI. They stole cloud credentials as soon as Python started ([PYSEC-2026-4388](https://osv.dev/vulnerability/PYSEC-2026-4388)). They were removed, but anyone who installed "the latest version" that day was hit. So never install "the latest version". Install exact versions with hashes, at least a week old: [supply chain safety](../../docs/supply-chain.md).

**Not deployed by this kit:** Foundry Agent Service. You can build a prompt agent in the Foundry portal on the project from `azd up`. If you will ever need the agent inside your own virtual network, choose that when you create the Foundry resource: it cannot be added later ([virtual networks](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks), page dated 2026-12-16).

## More mistakes to avoid

- **Trusting the arguments** because "the model is good at JSON".
- **Showing the model a stack trace.** It may repeat it to the user.
- **Vague descriptions.** "Gets data" gives the model nothing to choose by. Say what it returns, in which unit, and when to use it.
- **Taking the framework default for approval** without reading what it is.

## Interview questions

1. What is the difference between a chatbot with RAG and an agent?
2. A model asks to call `delete_order` with an ID from another customer. What stops it?
3. How do you keep an agent from running forever or costing too much?
4. When would you choose Foundry Agent Service over your own loop or Agent Framework?

<details>
<summary>Model answers</summary>

1. RAG always does the same steps: search, then answer. An agent lets the model choose the next step, call tools, see the results and decide again. That handles questions you did not plan for, and it costs predictability, latency and tokens. If the steps are known, I do not use an agent.
2. My code, not the model. The tool checks the arguments against a schema, then checks that the signed-in user may touch that order, using the user's identity and not a value from the model. Because it is a write action it also needs a person's approval. The refusal goes back to the model as data and is logged.
3. A step limit, a time limit and a token budget per run, short tool results, and an alert on steps per run. When a limit is hit, the user gets an honest message. I watch the 95th percentile, not the average, because a few long runs cause most of the cost.
4. When I want Microsoft to run the loop, the conversation state and the built-in tools, and the team does not want to host anything. I choose Agent Framework when I need custom control flow, my own hosting or tests that run offline. I check the network plan first, because virtual network support must be chosen when the Foundry resource is created.

</details>

## Exam skills

AI-103 (implement agent solutions), AZ-305 (choose an application architecture).
