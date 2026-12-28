# Module 16: Bridge to low-code

- **You will build:** a check that tells you whether somebody else's agent can use your tools, and an agreement between two teams.
- **Time:** about 3 hours. Little time? Do task 16.4 (45 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

A hotel has a reception and a kitchen. The reception talks to the guests, knows the house rules and changes its words every week. The kitchen cooks. Guests never see it, and it works by recipes and tests. Between them is a hatch with a menu.

**Low-code** means building software mostly by clicking and writing sentences instead of code. **Microsoft Copilot Studio** is the low-code product for agents. It is a good reception: the business team changes the conversation without waiting for developers, and people use it in Microsoft Teams. Your code is the kitchen: special search, strict tests, your own data.

Most trouble happens at the hatch, because each side assumes that the other one takes care of it. This is where the architect works.

You do not always need both. If people only ask simple questions about documents that are already in Microsoft 365, low-code alone is enough.

## What changes in Fernhollow Assist

The operations team wants an agent in Teams for the technicians. You already have what it needs: the **MCP server** of [module 08](../08-mcp-and-a2a/README.md), which offers your tools to any agent, and the app itself.

```mermaid
flowchart LR
    tech([technician<br/>in Teams]) --> agent[Copilot Studio agent<br/>operations team]
    agent --> door{sign-in, limits,<br/>agreed tool list}
    subgraph yours[your team]
        door --> mcp[MCP server<br/>module 08]
        door --> api[Fernhollow Assist API]
    end
```

**What this module cannot prove.** Our check plays the part of a low-code client. We built it from Microsoft's pages and one public report, not with the product itself. Nobody has tested it with a real Copilot Studio yet.

## Tasks

### Task 16.1: Knock like an older client

**Cost:** Local | **Time:** 30 min

1. Start the server of [module 08](../08-mcp-and-a2a/README.md): `python scripts/run_mcp_server.py`. It keeps running, so this terminal is busy now.
2. Open a **second** terminal in the kit's folder and type `.venv\Scripts\activate` there too. Run the check:

   ```bash
   python scripts/lowcode.py check http://127.0.0.1:8001/mcp
   ```

   It says `STOP`. Read the reason.
3. Stop the server with Ctrl+C. Start it again with `python scripts/run_mcp_server.py --older-clients`, and repeat step 2.
4. Try a real call, and then one for a turbine that does not exist:

   ```bash
   python scripts/lowcode.py check http://127.0.0.1:8001/mcp --call get_turbine turbine_id=T-07
   python scripts/lowcode.py check http://127.0.0.1:8001/mcp --call get_turbine turbine_id=T-99
   ```

5. **Stop the server with Ctrl+C.** It has no sign-in, so do not leave it running.

**What happened:** the MCP standard changed in July 2026. Older programs begin with a message called `initialize`, newer ones do not. A server that knows only the new way must refuse the older ones, and Copilot Studio seems to be one of them. So support both ways.

**Check it worked:** step 2 says `STOP` and `protocol version 2026-07-28 only`. Step 3 says `Ready.` In step 4, T-07 is fine. T-99 shows `FIX` and `1 to fix.`, and that is right here: the script writes `FIX` for every error, and this turbine does not exist. There is nothing for you to repair.

### Task 16.2: Write two checks

**Cost:** Local | **Time:** 60 min

Open `modules/16-bridge-to-low-code/starter/bridge_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. Can the other side read this tool?** Every input of a tool is a small dictionary. Four things in it cause trouble in Copilot Studio, according to Microsoft's pages and the public report:

| In the dictionary | It means | The trouble |
|---|---|---|
| `"$ref": "#/$defs/Site"` | "Look over there, under `Site`" | The whole tool disappears |
| `"type": ["string", "null"]` | Text, or nothing | The list of inputs is cut off |
| `"exclusiveMinimum": 0` | More than 0 | The tool fails with a format error |
| `"enum": ["open", "done"]` | Only these two values | The agent sees only "text". So the values must also be in the text under `"description"` |

Write `tool_problems`, which finds them. Two hints:

- `all_inputs` in the file is ready. It gives you every input with its name, also the ones inside other inputs.
- In an old version of this format, `exclusiveMinimum` was `true` or `false`, and that is fine. For Python, `True` is a number too. So ask `isinstance(limit, bool)` before you decide that a limit is a number.

```bash
pytest modules/16-bridge-to-low-code/starter -x -k "problem or fixed or numbers"
```

**B. Did we break their agent?** Write `contract_breaks`. It compares an old tool list with a new one.

```bash
pytest modules/16-bridge-to-low-code/starter -x -k "break"
```

**Check it worked:** the two commands say `9 passed` and `3 passed`.

<details>
<summary>Extra: the answer is too long</summary>

Copilot Studio takes at most 5 MB in one answer. Write `page`: send as many rows as fit, and say where to go on.

```bash
pytest modules/16-bridge-to-low-code/starter -x -k "fits or row or bytes"
```

</details>

### Task 16.3: Repair a tool list

**Cost:** Local | **Time:** 30 min

No code needed. A colleague wants to add a tool for work orders and sends you a new tool list. It also "cleans up" an old tool.

1. Make a copy to work on: `cp modules/16-bridge-to-low-code/starter/new-tools.json my-tools.json`
2. Compare it with the list that the agent uses today:

   ```bash
   python scripts/lowcode.py check my-tools.json --contract modules/16-bridge-to-low-code/tools.json
   ```

3. Repair `my-tools.json` until the check says `Ready.` This table helps:

   | The message says | Change this in the file |
   |---|---|
   | the description is missing or too short | Write at least five words: what the tool does, and when to use it |
   | no description | Say in a few words what belongs into this input |
   | uses `$ref` | Copy the text that it points to (under `$defs`) to this place |
   | has several types | Keep one type, for example `"type": "string"`. An input is optional when it is not in the `required` list |
   | `exclusiveMinimum` is a number | Use `minimum`. "More than 0" becomes `"minimum": 1` |
   | the fixed values get lost | Write the values into the description |
   | removed or renamed | Bring the old name back, in `properties` and in the `required` list |
   | is required now | Take the new name out of the `required` list |

4. Two lines still say `TEST`. What would you test, and why is it not an error?

<details>
<summary>Compare</summary>

Nothing breaks, but the agent chooses tools by their descriptions. New words can change its choice, so run your test questions again ([module 09](../09-evaluation-and-safety/README.md)).

One possible list is [new-tools-solution.json](starter/new-tools-solution.json).

</details>

**Check it worked:** the check says `Ready.`

### Task 16.4: Write the agreement

**Cost:** Local | **Time:** 45 min

The operations team wants to start next month: 200 technicians, about 5 questions a day each, on 20 days a month. Their agent calls your app. Before you say yes, write one page with six lines. For each line: what do we agree, and who does it?

| Line | The question | What you should know |
|---|---|---|
| 1. Identity | Whose account does the agent use when it calls you? | Normally each technician signs in. The person who builds the agent can also switch to one shared account. Your app has no sign-in today |
| 2. Network | How does it reach you? | Copilot Studio runs in Microsoft's cloud. So there are two ways. A public address with a sign-in is quick, but everybody on the internet can knock. Or your network team connects your private network with Microsoft's cloud, which takes longer |
| 3. Limits | What happens at 7 in the morning, when everybody asks at once? | The agent takes at most 100 messages a minute. Your app answers about 13 questions a minute |
| 4. Cost | What does a month cost, on both sides? | In front, 0.05 to 0.07 USD for each question, or nothing for people who have a Microsoft 365 Copilot licence and use their own account. Behind, about 0.0022 USD for the AI model, and the computers that run your app |
| 5. Ownership | A technician gets a wrong answer. Who looks first? | Operations can see which tool the agent chose. You can see when it was called, but not the question |
| 6. Release | You want to rename a tool. What do you do? | The agent finds a tool by its name |

<details>
<summary>One possible answer</summary>

1. **Identity:** as the technician who asks, never as the maker of the agent. Your app has no sign-in today, so your team adds one first.
2. **Network:** for the first weeks, a public address with a sign-in. It is open to the internet, so the security team agrees in writing. Later the network team connects the private network, and your team tests it.
3. **Limits:** 200 questions in one minute are twice the limit of 100 messages in front. Behind, our app answers only about 13 a minute. Operations starts with one site. Before the others join, your team raises the limit of the AI model and tests the busiest minute.
4. **Cost:** 200 x 5 x 20 = 20,000 questions. In front: 1,000 to 1,400 USD a month. Technicians with a Microsoft 365 Copilot licence are free, because each one uses their own account. Behind: about 44 USD for the AI model, plus hosting. Each side pays for its part.
5. **Ownership:** operations looks first. Did the agent choose the right tool, with the right question? If yes, and the answer of the tool is wrong, your team takes over. Both sides note the time and the tool, so that they talk about the same call.
6. **Release:** you do not rename. You add a tool with the new name, and both work until an agreed date. Operations changes its agent, then you remove the old tool.

</details>

**Check it worked:** every line names a person or a team, and lines 3 and 4 contain a number.

The sources behind this table are on a page of their own, [six things to agree on](six-things.md). You need it only before you talk to a real team.

## Check yourself

1. You rename a tool. Your own tests are green. Who has a problem?
2. The agent in Teams calls your server with the account of the person who built it. What is wrong?
3. When is low-code alone enough?

<details>
<summary>Answers</summary>

1. The other team. Their agent looks for the old name.
2. In your log, 200 technicians are one person, and everybody sees what this one person may see.
3. When people ask simple questions about documents that are already in Microsoft 365.

</details>

## Common mistakes

- **Testing only with your own client.** It works on your computer and fails with the product.
- **Putting a server on the internet "just for the test", without a sign-in.**
- **Comparing only the prices of the models.** The agent in front usually costs more than the tokens behind it.

## Clean up

Stop the server with Ctrl+C. Delete `my-tools.json`.

## Next

- **Go on:** this was the last module. Put everything together in the [capstone](../../docs/capstone.md).
- **With Azure or a real model (optional):** [connect a real Copilot Studio agent](in-copilot-studio.md). A trial is enough. The sister kit shows how to build the agent itself: [copilot-studio-architect-kit](https://github.com/shashikantdev3/copilot-studio-architect-kit).
- **For your second visit:** the [architect page](architect-depth.md), about how people reach you, and what to do when tools change. It also has an optional task, 16.5.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
