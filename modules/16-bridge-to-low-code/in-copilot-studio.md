# The bridge in Copilot Studio

Optional. Do the tasks on your computer first: [module 16](README.md).

**Not tested yet.** We wrote these steps from Microsoft's pages on 25 December 2026. Nobody has run them in a real tenant. If a step is different for you, please open an issue.

**You need:**

- Copilot Studio. A [trial](https://learn.microsoft.com/microsoft-copilot-studio/requirements-licensing-subscriptions) is enough for testing. It needs a work or school account.
- The right to register apps in Entra ID.
- [Visual Studio Code](https://code.visualstudio.com/docs/debugtest/port-forwarding) and a GitHub account.

**Before you start:** in a team or enterprise subscription, ask your administrator first. A tunnel to a laptop may not be allowed. Use only the sample data of this kit.

## The task

### Task 16.6: Connect a real agent

**Cost:** Needs licence | **Time:** 3 hours

The three parts below belong together. You register two apps, put your server on the internet behind a sign-in, and connect an agent.

## Part A: Two app registrations

Open the Entra admin center, `entra.microsoft.com`.

1. Register an app for the **server**. Under **Expose an API**, accept the suggested address `api://...` and add a scope with the name `read` ([Microsoft's steps](https://learn.microsoft.com/entra/identity-platform/quickstart-configure-app-expose-web-apis)).
2. Open the **Manifest** of this app and set `requestedAccessTokenVersion` to `2`. Without this, our server refuses every token.
3. Register an app for the **connector**. Under **API permissions**, add the `read` scope of the first app.
4. Create a client secret for the connector app. Keep it in your password manager, never in a file of this kit.

Write down three IDs: the tenant, the server app and the connector app. Take the **Application (client) ID** of each app, not the object ID. For the secret, copy its **Value**, not its ID. The value is shown only once.

## Part B: The server, locked first, then on the internet

The order matters. Lock first, and open the port last.

1. Stop every server that still runs from task 16.1. It uses the same port and has no lock.
2. Start the server with your IDs:

   ```bash
   python scripts/run_mcp_server.py --older-clients --tenant TENANT_ID --audience SERVER_APP_ID
   ```

3. Test the lock on your own computer, from a second terminal:

   ```bash
   python scripts/lowcode.py check http://127.0.0.1:8001/mcp
   ```

   It must say `STOP` and `HTTP 401`. If it says `Ready.`, do not go on.
4. In Visual Studio Code, open the **Ports** view, forward port 8001 and set its visibility to **Public**. Copy the address.
5. Stop the server. Start it again with the same command and `--public-url https://YOUR-ADDRESS` at the end.

**Check it worked:** `python scripts/lowcode.py check https://YOUR-ADDRESS/mcp` also says `STOP` and `HTTP 401`. If it says `Ready.`, everybody can use your server. Close the port at once.

## Part C: The agent

Open Copilot Studio, `copilotstudio.microsoft.com`.

1. Select the three dots at the bottom of the side bar, then **Open classic experience** ([where it is](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/switch-experiences)). It counts for this session only. Create an agent.
2. Go to **Tools > Add a tool > New tool > Model Context Protocol**. Enter a name, a description that says when to use the server, and your address with `/mcp` at the end.
3. Select **OAuth 2.0**, then **Manual**, and fill in:

   | Field | Value |
   |---|---|
   | Client ID, Client secret | From the connector app |
   | Authorization URL | `https://login.microsoftonline.com/TENANT_ID/oauth2/v2.0/authorize` |
   | Token URL template and Refresh URL | `https://login.microsoftonline.com/TENANT_ID/oauth2/v2.0/token` |
   | Scopes | `api://SERVER_APP_ID/read offline_access` |

4. Select **Create** and copy the callback URL. In the connector app, add it under **Authentication** as a redirect URI of the type **Web**.
5. Select **Next**, create the connection, sign in, and select **Add to agent**.
6. Open the settings of the MCP server. Switch **Allow all** off, choose the three tools yourself, and select **Save**.
7. In the settings of the agent, check that [generative orchestration](https://learn.microsoft.com/microsoft-copilot-studio/nlu-gpt-overview) is on, and which model runs the agent. A reasoning model costs much more.
8. Ask in the test chat: "Why is T-07 stopped?"

**Check it worked:** the answer names the fault Y-310. In the terminal of the server, look for the first line with `'initialize'` or `'server/discover'`. It shows the protocol version that Copilot Studio asks for. Please share that one line in an issue. Microsoft's pages do not say it, and we know only one [public report](https://github.com/XukuLLC/attesto_mcp_server/issues/6): `2024-11-05`.

The names of the fields are from [Microsoft's steps](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-existing-server-to-agent) (page dated 2026-11-18). The values for Entra ID follow the pattern of Microsoft's guide for [its own MCP server](https://learn.microsoft.com/graph/mcp-server/use-it-admins-mcp-server-copilot-studio) (2026-12-09).

## If it does not work

Look at the terminal of the server first. It writes one line for each call, also for a refused one. The exact reason is only there. The caller gets a short, fixed text, because a stranger should not learn how your check works.

| The server writes | Probably | Do this |
|---|---|---|
| No line at all | The address is wrong, or a data policy blocks the connector | Repeat the check of part B, then ask the administrator |
| `401`, with `InvalidIssuerError` or `InvalidAudienceError` | A version 1 token, or a token for another app | Part A step 2, then the scope in part C step 3 |
| `401`, "Send an access token" | Copilot Studio calls without a sign-in | Part C step 3: is it OAuth 2.0? |
| `403`, "needs the permission" | The token has no `read` permission | Part A step 3, and consent by you or an administrator |
| `403`, "origin" | The caller says it is a web page. Our server refuses that | Tell us in an issue. We did not expect it |
| Sign-in fails with a redirect error | The callback URL is missing in the connector app | Part C step 4 |
| The agent answers without the tool | The description, or the tool is switched off | Say in the description when to use it |

Never paste a token into a chat, a ticket or a website to look at it.

## The same with the API

If you have deployed the app with `azd up`, you can also connect the API:

1. Write the file: `python scripts/lowcode.py connector api --host YOUR-APP-HOST --out api-connector.json`
2. In your agent, go to **Tools > Add a tool > New tool > Custom connector**. Power Apps opens. Select **New custom connector > Import OpenAPI file**.
3. Add the new connector to your agent as a tool. Before other people use the agent, share the connector with them in Power Apps.

Our API has no sign-in, so use only the sample data and run `azd down` afterwards.

## Clean up

1. In Visual Studio Code, stop forwarding the port. Then stop the server with Ctrl+C.
2. In Copilot Studio, delete the agent. In Power Apps, delete the connection and the custom connector.
3. In Entra ID, delete both app registrations. The secret stops working. Entra ID keeps deleted apps for 30 days, so remove them for good under **Deleted applications**, if your role allows it ([how](https://learn.microsoft.com/entra/identity-platform/howto-restore-app)).
