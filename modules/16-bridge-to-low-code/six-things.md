# Six things to agree on

Optional. These are the facts and sources behind [task 16.4](README.md#task-164-write-the-agreement). You need them when you write such an agreement for a real team, or before an interview.

All pages were read on 25 December 2026. The date in brackets is the author's date in the page data. The page itself can show a later update. The facts are about the standard harness of Copilot Studio, unless a line says something else.

## 1. Identity

This is where most designs go wrong.

- **Whose name arrives?** By default each user signs in. The maker of the agent can switch to **maker-provided credentials** ([connectors](https://learn.microsoft.com/microsoft-copilot-studio/advanced-connectors), 2026-08-18). Then everybody acts as that one person. Fine for a phone list, wrong for restricted data.
- **With OAuth there is always a person.** Custom connectors cannot sign in as an app without a user ([questions](https://learn.microsoft.com/connectors/custom-connectors/faq), 2026-10-30). So the token carries the permissions of a user, in a field called `scp`. Our server reads it.
- **Register the connector yourself.** The wizard offers automatic registration, but Entra ID [does not support it](https://learn.microsoft.com/plugins/plugin-authentication-dynamic-client-registration) (2026-11-10).
- **Ask for version 2 tokens.** By default Entra ID makes version 1 tokens for your API. They have another issuer, and often another audience. Our server refuses them. The setting is [`requestedAccessTokenVersion`](https://learn.microsoft.com/entra/identity-platform/reference-microsoft-graph-app-manifest).
- **API keys** are possible, but a key says nothing about the person. This kit does not use them.
- **Not every channel can sign in.** Teams, SharePoint and your own website can. The demo website and the mobile app cannot ([list](https://learn.microsoft.com/microsoft-copilot-studio/configure-enduser-authentication), 2026-10-14).

## 2. Network

Copilot Studio runs in Microsoft's cloud and cannot see your laptop or a private address. Power Platform can send the calls of custom connectors [through your virtual network](https://learn.microsoft.com/power-platform/admin/vnet-support-overview) (2026-11-17). MCP servers use such connectors, so a private one should work. But no Microsoft page says so for MCP: the [Copilot Studio page](https://learn.microsoft.com/microsoft-copilot-studio/admin-network-isolation-vnet) (2026-04-29) does not mention it. A [public lab](https://github.com/asevillano/mcp-private-lab) of November 2026 (in Spanish) reports that it works. **Test it before you promise it.** You need a Managed Environment. A trial environment is not enough.

**Rules of the administrator.** MCP servers are connectors, so [data policies](https://learn.microsoft.com/microsoft-copilot-studio/admin-data-loss-prevention) (2026-10-01) apply. If a policy blocks your connector, the tools are gone. Two connectors in different groups cannot be used together. Ask the Power Platform administrator early.

## 3. Limits

| What | Limit | Source |
|---|---|---|
| Transport | Streamable HTTP only (the normal MCP transport over the internet) | [Connect a server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-existing-server-to-agent) (2026-11-18) |
| Tools per agent | 128. Best results with 25 to 30 | [Tools](https://learn.microsoft.com/microsoft-copilot-studio/add-tools-custom-agent) (2026-11-16) |
| One answer through a connector | 5 MB, and it must fit into the model together with the conversation | [Quotas](https://learn.microsoft.com/microsoft-copilot-studio/requirements-quotas) (2026-10-27) |
| Messages to an agent that uses AI, for the whole environment | Pay-as-you-go: 100 a minute, 2,000 an hour. Trial: 10 and 200 | the same page |
| Time for one tool call | 120 seconds, documented for the Microsoft Copilot harness only | [Runtime limits](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/runtime-limits) (2026-11-27) |
| New, removed or renamed tools | Reach the agent within about 12 to 24 hours, and then somebody must publish it | [Known issues](https://learn.microsoft.com/microsoft-copilot-studio/mcp-troubleshooting) (2026-11-12) |
| Description of an API | OpenAPI 2.0, under 1 MB | [Custom connectors](https://learn.microsoft.com/connectors/custom-connectors/define-openapi-definition) (2026-06-03) |

Your side has limits too. With the default quota of this kit (30,000 tokens a minute, about 2,150 per question), our API answers about 13 questions a minute. You can [raise it](../../docs/profiles.md#sizes-and-caps). The MCP tools do not write an answer, so this limit does not apply to them. Only the search in the manuals uses a model, for one small embedding per call.

The schema problems of task 16.2 are from the known-issues page. In Python they happen easily: `Field(gt=0)` writes `exclusiveMinimum`, and a nested model writes `$ref`.

## 4. Cost

Copilot Studio is paid in **Copilot Credits**, 0.01 USD each with pay-as-you-go ([meters](https://learn.microsoft.com/power-platform/admin/pay-as-you-go-meters), 2026-10-14). An agent action, such as a tool call, costs 5 credits and a generative answer 2 ([rates](https://learn.microsoft.com/microsoft-copilot-studio/requirements-messages-management), 2026-11-24). So we estimate 0.05 to 0.07 USD for a question with one tool call. An answer from our own API costs about 0.0022 USD for tokens ([costs](../../docs/costs.md)), so the front costs more than 20 times as much. With the MCP server, our side pays little more than the hosting. **Check which model runs the agent.** A reasoning model also costs 10 credits per 1,000 tokens. In Microsoft's own example, one message costs 141 credits for this part alone, about 1.41 USD. Employees with a Microsoft 365 Copilot licence are not charged when the agent runs in their name.

## 5. Ownership

A wrong answer can start on either side, so both need to see their half.

- **Their half:** the [activity map](https://learn.microsoft.com/microsoft-copilot-studio/authoring-review-activity) (2026-11-19) in Copilot Studio shows which tool the agent chose, and with which inputs. By default you see only your own conversations. An administrator must allow the team to see others.
- **Your half:** the log of your service. Our MCP server writes the time, the tool and the program, but not the question, because questions can contain personal data.
- **When your service is down,** the agent can still write an answer, without your facts. Agree on a sentence for this case, such as "I cannot reach the manuals. Call the control room." The operations team puts it into the instructions of the agent and tests it.

## 6. Release

The two sides are released separately. This is useful, and it is also the risk.

- **Your side:** the tool list is a contract. `tests/test_lowcode.py` compares our tools with [tools.json](tools.json) and fails when a change would break a caller. Also ask the other team to switch **Allow all** off. Otherwise every new tool of your server is switched on by default ([tool selection](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-components-to-agent), 2026-10-30).
- **Their side:** agents move from test to production in **solutions**. A custom connector must be imported [first and on its own](https://learn.microsoft.com/connectors/custom-connectors/customconnectorssolutions) (2026-10-30). The address and the client ID belong in [environment variables](https://learn.microsoft.com/connectors/custom-connectors/environment-variables) (2026-02-20).
- **Both sides:** a client secret expires, and then every technician is locked out on the same day. Put the date in a calendar, or use a [managed identity for the connector](https://learn.microsoft.com/connectors/custom-connectors/azure-active-directory-authentication) (2026-04-29).

## Next

Back to [module 16](README.md).
