# Module 08: MCP servers, MCP clients and A2A

**You will build:** a small server that offers the technician tools through the open MCP standard, a client that connects your agent to it, and the token check that keeps strangers out.
**Time:** about 4 hours. **Cost:** Local for everything. **Week:** 7.
**You know it worked when:** the agent from module 06 answers the same question, but its tools now come from another process at `http://127.0.0.1:8001/mcp`.
**Short on time?** Do tasks 08.1 and 08.2 (90 minutes). You do not write code? Then read the reference answer instead of writing it.
**Certifications:** AI-103 (implement agent solutions: tools and MCP), AZ-305 (design authentication and integration).
**Unknown word?** Look in the [glossary](../../docs/glossary.md).

## The idea in plain English

In module 06 the tools lived inside your agent. Soon another team builds a different agent and wants the same tools. Copying the code is a bad answer.

Think of power sockets. Before there was a standard, every machine needed its own wiring. With one socket, any machine fits any wall. **MCP** (Model Context Protocol) is that socket for AI tools: one way to ask "which tools do you have?" and "run this one, please".

- The **MCP server** offers tools. You run it near the data.
- The **MCP client** sits inside the agent and calls them.

MCP connects an agent to **tools**. A second standard, **A2A** (Agent2Agent), connects an agent to **another agent** that thinks for itself. A tool is like a calculator that you use. A2A is like a colleague in another company: you send a request, they work in their own way, and you get a result later.

Learn MCP first. You need A2A only when another team or supplier runs its own agent.

## What changes in Fernhollow Assist

New: `src/fernhollow/mcp_server.py`, `mcp_client.py`, `tokens.py` and `scripts/run_mcp_server.py`. The tools themselves do not change.

```mermaid
flowchart LR
    subgraph one[Process 1: the agent]
        loop[agent loop<br/>module 06] --> cl[MCP client]
    end
    subgraph two[Process 2: the MCP server]
        chk{origin, token,<br/>headers} --> t[get_turbine<br/>find_parts<br/>search_manuals]
    end
    other([another team's agent]) -->|"POST /mcp"| chk
    cl -->|"POST /mcp<br/>tools/list, tools/call"| chk
```

One call looks like this. It is an ordinary HTTP POST with three extra headers and JSON:

```text
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: get_turbine
```

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/call",
 "params": {"name": "get_turbine", "arguments": {"turbine_id": "T-07"},
            "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
                      "io.modelcontextprotocol/clientCapabilities": {}}}}
```

## Tasks

### Task 08.1: Move the tools out of the agent

**Cost:** Local | **Time:** 20 min

1. In a first terminal, start the server: `python scripts/run_mcp_server.py`.
2. In a second terminal, ask the agent to use it:

   ```bash
   python scripts/run_agent.py --mcp http://127.0.0.1:8001/mcp "Why is T-07 stopped, and do we have a yaw motor?"
   ```

3. Stop the server with Ctrl+C and ask again. The error says which address did not answer.
4. Open `src/fernhollow/mcp_client.py` and find `remote_tools`. The server says which tools are read-only. Why does this function ignore that?

**Check it worked:** step 2 gives the same three tool calls as in module 06. For step 4: the server's word is a claim, not a fact. You decide which tools you trust.

### Task 08.2: Write the heart of a server

**Cost:** Local | **Time:** 60 min

1. Open `modules/08-mcp-and-a2a/starter/mcp_starter.py`. Write `check_claims`, then `handle`.
2. Run `pytest modules/08-mcp-and-a2a/starter` until it passes. The reference answer is `solution.py`.
3. Compare with `src/fernhollow/mcp_server.py`. Find three checks there that yours does not have.

**Check it worked:** all 11 tests pass. Three extra checks are, for example: the origin of the request, headers that match the body, and the size of the message.

### Task 08.3: Try to get in

**Cost:** Local | **Time:** 45 min

1. Run `pytest tests/test_mcp.py`, then open that file and find `test_bad_tokens_get_401_and_a_hint_where_to_sign_in`. It tries nine bad callers.
2. Switch the audience check off. In `src/fernhollow/tokens.py`, change the `options` line to `options={"require": ["exp", "iss"], "verify_aud": False},` and run the tests again. Which one fails?
3. Undo it: `git restore src/fernhollow/tokens.py`.

**Check it worked:** you can explain the attack. Somebody has a valid token for another app in your tenant, and without the audience check it opens your server too.

### Task 08.4: Read an agent card

**Cost:** Local | **Time:** 30 min

An A2A agent describes itself in a JSON file, the **agent card**. Clients look for it at `/.well-known/agent-card.json`.

1. Open [agent-card.json](agent-card.json). Find who the agent is, where to call it, and what it can do.
2. Add a second skill for spare parts. Then compare:

   <details>
   <summary>One possible answer</summary>

   ```json
   {
     "id": "spare-parts",
     "name": "Spare parts",
     "description": "Finds a spare part by name or number, with price, stock and delivery time.",
     "tags": ["parts", "stock"]
   }
   ```

   Do not forget the comma between the two skills.

   </details>

3. Decide for each case: MCP server or A2A agent?
   - The parts supplier offers a price list that your agent can query.
   - The parts supplier offers an assistant that negotiates delivery dates and may take a day to answer.

**Check it worked:** the price list is a tool (MCP). The negotiation is another agent with its own state (A2A).

### Task 08.5: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: what MCP standardises, when A2A is the better choice, and why a valid token is not always the right token.

**Check it worked:** all three points in about a minute, without notes.

## Architect depth

Optional on a first read. Read the security part before you put an MCP server on a network.

**Do you need MCP at all?** If one app uses the tool, a function is simpler and safer. MCP pays off when several agents or teams share tools, or when a product such as Copilot Studio or Foundry must call them.

**Which version?** This module uses the specification of [28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/changelog). It made MCP stateless: no `initialize` call and no session ID, so any copy of the server can answer any request, and a normal load balancer works. Many tutorials and products still use the older version with sessions. When you connect two products, check which versions both sides support. The official SDKs handle both.

**Our server is for learning.** It supports tools only, one protocol version, no streaming, and no rate limit. For real use, take the official SDK. In the Python SDK 2.x the class is called `MCPServer`. It was `FastMCP` in version 1, and old samples with that import fail. It also checks the host name of every request. By default it accepts only your own computer, and a real name gets HTTP 421 until you add it to the allowed hosts. **Watch out in a container:** a server that listens on `0.0.0.0` has this check switched off, without a warning. Set the allowed hosts yourself. (Tried with version 2.3.0 on 25 December 2026. The official client also works with our server.)

**Where to host it on Azure:**

| Option | Good for | Watch out |
|---|---|---|
| Container Apps | Any language, scale to zero, built-in Entra sign-in | You own the image and its updates |
| Azure Functions, MCP extension | Small tools, pay per call | Function keys identify an app, not a user |
| API Management | Turn an existing REST API into tools; quotas and logs | Tools only, no prompts; not in the Consumption tier |
| Foundry toolbox | One governed endpoint for many Foundry tools | It does not enforce approval; your agent must |

Sources: [choosing a service](https://learn.microsoft.com/azure/container-apps/mcp-choosing-azure-service) (page dated 2026-06-02) and [MCP in API Management](https://learn.microsoft.com/azure/api-management/mcp-server-overview) (2026-10-20). The kit deploys none of these; challenge C08.1 is the Container Apps version.

**Security, in the order it goes wrong:**

1. **No sign-in.** An MCP server on the internet without authentication is an open door to your data. The script here refuses to listen on other addresses without a token check.
2. **The wrong audience.** Check `aud`, `iss`, `exp` and the permission. The Python SDK had a security hole here ([CVE-2026-116684](https://osv.dev/vulnerability/CVE-2026-116684)). Updating the package is not enough: you must also switch the audience check on in your own code.
3. **Passing the token on.** The server must not send the caller's token to the next API. Instead it uses its own managed identity. Or it exchanges the caller's token for a new one that is made for the next API; this is called **on-behalf-of**.
4. **A web page calls your local server** (DNS rebinding). Check the `Origin` header and listen on `127.0.0.1` only.
5. **Tool poisoning.** Descriptions and results from somebody else's server go into your prompt. A new version can change them. Allow tools by name, and review changes.

**Approval settings are not the same everywhere.** Foundry's MCP tool asks for approval by default (`require_approval: always`), but an empty list in `allowed_tools` allows **all** tools ([MCP in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/model-context-protocol), page dated 2026-12-16). Microsoft Agent Framework is the opposite: no approval unless you set it.

**A2A in short.** Version 1.0. The client sends the header `A2A-Version: 1.0` (without it, servers assume 0.3), calls `SendMessage` and gets a message or a **task** with a state such as working, input required or completed. Foundry agents can offer an A2A endpoint, and Copilot Studio can call A2A agents. Treat the other agent's answer as untrusted input, and never send your credentials to an address just because a card names it. Details: [A2A specification](https://a2a-protocol.org/latest/specification/).

## Common mistakes

- **Wrapping a whole REST API as 80 tools.** The model gets lost. Offer a few tools that match real tasks.
- **Following a tutorial for the old protocol or SDK 1.x** with today's packages.
- **Checking the signature but not the audience.**
- **Trusting `readOnlyHint`** from a server that you do not own.
- **Using A2A between two parts of the same app.** A function call is enough.
- **Raw exceptions in tool errors.** They can show table names or connection details to the model and the user.

## Interview questions

1. What does MCP give you that a normal REST API does not?
2. How do you secure an MCP server that reads customer data?
3. What changed when MCP became stateless, and why does an architect care?
4. When do you choose A2A over MCP?

<details>
<summary>Model answers</summary>

1. Discovery and one common shape. A client can ask which tools exist, with descriptions and schemas made for a model, and every MCP client can use them without special code. It does not replace the API: usually the MCP server is a thin layer over it, with fewer and clearer operations.
2. Entra ID in front. The server validates signature, issuer, audience, expiry and permission, and shows each caller only the tools they may use. It calls the data source with its own identity or on behalf of the user, never with the received token. Reads and writes are separate permissions, writes need approval in the client, and calls are logged with user, tool and result. It has rate limits and sits behind a gateway or in a private network.
3. Before, a client opened a session and the server had to remember it, so you needed sticky sessions or shared storage. Now each request carries its version and capabilities. The server can scale out and to zero like any web API, and gateways can route by header. If a process has several steps, that state must be explicit, signed and tied to the user.
4. When the other side is an agent that another team or company owns, has its own state, and may need time or ask questions back. For a lookup or an action with a clear input and output, a tool over MCP is simpler and easier to test.

</details>

## Clean up

Stop the server with Ctrl+C. Nothing was deployed.

## Next

Pick a [challenge](CHALLENGES.md). In [module 09](../09-evaluation-and-safety/README.md) you measure whether all of this is good and safe enough to release.
