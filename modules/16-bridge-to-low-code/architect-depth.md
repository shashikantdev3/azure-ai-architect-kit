# Module 16, architect depth: Bridge to low-code

For your second visit, after the tasks in [module 16](README.md). You need this page when you design such a system for real users, or before an interview.

**When low-code, when code?**

| Your situation | Choose |
|---|---|
| Simple questions about documents that are already in Microsoft 365 | Low-code alone |
| The business team owns the conversation, people work in Teams, and one step needs special search, strict tests or your own data | **Low-code in front, your service behind** |
| Your own product with its own screen, or full control over every answer | Code alone |

**Which kind of agent?** Copilot Studio has three engines, called **harnesses** ([overview](https://learn.microsoft.com/microsoft-copilot-studio/harnesses-overview), 2026-11-13):

| Harness | Made for | MCP servers | Cost of testing |
|---|---|---|---|
| Standard | Clear rules and topics | Yes | [None](https://learn.microsoft.com/microsoft-copilot-studio/faq-billing-licensing) in the test chat |
| Microsoft Copilot | Long tasks with many steps | [Preview](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-add-mcp-server) | [You pay](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/billing-credit-overview) from the moment you start building |
| Customer Conversation | Customers, by chat or phone | [Yes](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/tools-add-mcp-server-customer-conversation) | [Can cost credits](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/overview-customer-conversation) |

This module uses the standard harness.

**Which door do you offer?**

| Door | Choose it when | Watch |
|---|---|---|
| **MCP server** | The agent should pick from a few small tools | It needs generative orchestration, where the model picks the tools ([overview](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp), 2026-11-19) |
| **API through a custom connector** | You return one finished answer, or the words must stay as they are | Two models write: yours, then the agent's. It can rephrase your answer and lose links |
| **A2A** | Your side is an agent that thinks for itself | Two agents think: more cost and more to test ([Microsoft's steps](https://learn.microsoft.com/microsoft-copilot-studio/add-agent-agent-to-agent), 2026-08-26) |

For Fernhollow this is a safety question. A lockout/tagout step (switch off and lock a machine before work) must not be rephrased. For a connector you can choose **Send specific response**, which shows your text as it is. The settings of an MCP server do not have this choice ([tools](https://learn.microsoft.com/microsoft-copilot-studio/add-tools-custom-agent), 2026-11-16).

**Trial.** You need a work or school account. You can build and test, but not publish ([trial](https://learn.microsoft.com/microsoft-copilot-studio/requirements-licensing-subscriptions), 2026-10-27). The small Copilot Studio plan inside some Microsoft 365 subscriptions has no generative orchestration, so it cannot use MCP.

**The price of supporting older clients.** Some teams put a gateway in front of the server and block single tools there. Newer clients repeat the tool name in an [HTTP header](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), so this is easy. Older clients do not, so such a rule does not see their calls.

## Practise

### Task 16.5: Describe your service for a connector

**Cost:** Local | **Time:** 30 min

Copilot Studio usually reaches other systems through a **connector**. A **custom connector** is one that you describe yourself, in a file.

1. Write one file for the API and one for the MCP server:

   ```bash
   python scripts/lowcode.py connector api --host my-app.example.com --out api-connector.json
   python scripts/lowcode.py connector mcp --host my-server.example.com --tenant my-tenant --server-app my-server-id --out mcp-connector.json
   ```

2. Find in the files: the version of the description format, the line that says "this is an MCP server", and the permission that a user must have.
3. Start the API with `python scripts/run_local.py` and open `http://127.0.0.1:8000/openapi.json`. Which version of the format does the API itself write?
4. The first command prints a warning. What does it mean for the API that `azd up` puts on the internet?

**Check it worked:** the files say `"swagger": "2.0"`, `x-ms-agentic-protocol` and `api://my-server-id/read`. The API itself writes 3.1.0, which custom connectors cannot read. For step 4: our API has no sign-in. Anybody who knows the address can ask questions, and you pay for the model.

## Interview questions

1. When do you put a low-code agent in front of a pro-code service, and when not?
2. The agent works for its maker, but every other user gets HTTP 401. What do you check?
3. Your MCP server passes all tests. What do you still check before Copilot Studio uses it?
4. The business team wants to release weekly, your team monthly. How do you keep them from breaking each other?

<details>
<summary>Model answers</summary>

1. When the business team owns the conversation and people work in Teams, but one step needs special search, strict tests, or your own data and rules. Not when simple questions about Microsoft 365 documents are the whole job: then low-code alone is enough. Not for your own product with very many requests either, because you pay per action and have less control.
2. What differs between the maker and the users: their connection, their consent, and perhaps the tool ran with the maker's credentials in the test. Then the claims of a refused token: is the audience our server, is it version 2, is it from our tenant? I do not solve it by giving everybody the maker's credentials.
3. The protocol version and the transport, because an older client cannot open a new-only server. The schemas, because references and lists of types cause trouble. The descriptions, because the agent chooses by them. The size and time of the answers, the sign-in with a wrong token, and the data policy of the environment.
4. With a contract. The tool list is tested in CI. Additions are free. A rename or a new required input needs a second tool beside the old one and an agreed end date. After a new description, the test questions run again. Then both sides can release when they want.

</details>

## Exam skills

AB-100 (architect agentic AI business solutions), AB-620 (build agents in Copilot Studio).
