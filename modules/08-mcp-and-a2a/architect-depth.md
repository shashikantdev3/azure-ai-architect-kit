# Module 08, architect depth: MCP servers, MCP clients and A2A

For your second visit, after the tasks in [module 08](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

**In the code:** `mcp_server.py`, `mcp_client.py` and `tokens.py` in `src/fernhollow`, and `scripts/run_mcp_server.py`.

**Do you need MCP at all?** If one app uses the tool, a function is simpler and safer. MCP pays off when several agents or teams share tools, or when a product such as Copilot Studio or Foundry must call them.

**Which version?** This module uses the specification of [28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/changelog). It made MCP stateless: no `initialize` call and no session ID, so any copy of the server can answer any request, and a normal load balancer works. Many tutorials and products still use the older version with sessions. When you connect two products, check which versions both sides support. The official SDKs handle both. Our server can too, with the switch `--older-clients`: see [module 16](../16-bridge-to-low-code/README.md).

**Our server is for learning.** It supports tools only, no streaming, and no rate limit. For real use, take the official SDK. In the Python SDK 2.x the class is called `MCPServer`. It was `FastMCP` in version 1, and old samples with that import fail. It also checks the host name of every request. By default it accepts only your own computer, and a real name gets HTTP 421 until you add it to the allowed hosts. **Watch out in a container:** a server that listens on `0.0.0.0` has this check switched off, without a warning. Set the allowed hosts yourself. (Tried with version 2.3.0 on 25 December 2026. The official client also works with our server.)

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

## More mistakes to avoid

- **Following a tutorial for the old protocol or SDK 1.x** with today's packages.
- **Trusting `readOnlyHint`** from a server that you do not own.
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

## Exam skills

AI-103 (implement agent solutions: tools and MCP), AZ-305 (design authentication and integration).
