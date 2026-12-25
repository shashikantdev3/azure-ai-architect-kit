# Module 08: MCP servers, MCP clients and A2A

- **You will build:** a small server that offers the technician tools to any agent, and the check at its door that keeps strangers out.
- **Time:** about 2 hours. Little time? Do tasks 08.1 and 08.2 (80 minutes).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#agents-tests-and-operation-modules-06-to-10).
- **You do not write code?** This page is for people who do. The next section and task 08.1 (steps 1 to 4) work without code. Everything else for you is in the [route without code](../without-code.md).

## The idea in plain English

The purchasing team at Fernhollow builds its own agent. It wants to look up parts and prices too, and you already have a tool for that. Should they copy your code? Then every change has to be made twice.

It is better to offer the tool in one place, and to agree on how an agent asks for it. That agreement exists: **MCP** (Model Context Protocol). It says how to ask "which tools do you have?" and "run this one, please". Every agent that speaks MCP can use your tools.

- The **MCP server** offers tools. You run it near the data.
- The **MCP client** sits inside the agent and calls them.

There is a second standard, A2A, for agents that talk to other agents. You do not need it here. It has [its own page](a2a.md).

## What changes in Fernhollow Assist

The tools do not change. They only move into a program of their own.

```mermaid
flowchart LR
    subgraph one[Process 1: the agent]
        loop[agent loop<br/>module 06] --> cl[MCP client]
    end
    subgraph two[Process 2: the MCP server]
        chk{may this<br/>caller come in?} --> t[get_turbine<br/>find_parts<br/>search_manuals]
    end
    other([another team's agent]) -->|"POST /mcp"| chk
    cl -->|"POST /mcp<br/>tools/list, tools/call"| chk
```

<details>
<summary>What a call looks like on the network</summary>

It is an ordinary HTTP POST with three extra headers. The message itself is in task 08.2.

The headers:

```text
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: get_turbine
```

The message also has a part `_meta` with the version of the protocol, so that both sides speak the same one.

</details>

## Tasks

### Task 08.1: Move the tools out of the agent

**Cost:** Local | **Time:** 20 min

1. Start the server: `python scripts/run_mcp_server.py`. It keeps running, so this terminal is now busy.
2. Open a second terminal in the kit's folder and switch on the environment there too. Ask the agent to use the server:

   ```bash
   python scripts/run_agent.py --mcp http://127.0.0.1:8001/mcp "Why is T-07 stopped, and do we have a yaw motor?"
   ```

3. The answer looks the same as in module 06. The difference is in the first terminal: it shows one line for each call. The tools now run there, in another program.
4. Stop the server in the first terminal with Ctrl+C, and ask again. The error says which address did not answer.
5. The server says about each tool whether it only reads. Our agent ignores that and decides for itself. Why? (In the code: `remote_tools` in `src/fernhollow/mcp_client.py`.)

**Check it worked:** the first terminal shows `'tools/call get_turbine'`, `'tools/call find_parts'` and `'tools/call search_manuals'`. The answer to step 5: anybody can write "only reads" about a tool. Decide yourself which tools you trust.

### Task 08.2: Write the heart of a server

**Cost:** Local | **Time:** 60 min

Words you will meet in the file:

- **Token:** a kind of entry ticket. You get it when you sign in.
- **Claim:** one fact on that ticket. `aud` says which app it is for, `iss` (issuer) says who made it, and `exp` says when it ends.
- **Signature:** a seal that shows that nobody changed the ticket. It is already checked before your code runs.
- **JSON-RPC:** a simple way to write "run this function" in JSON. Its error numbers are fixed: `-32601` means unknown method, `-32602` means wrong arguments.

`check_claims` checks the ticket, and `handle` does the work behind the door. `handle` gets a message like this one:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/call",
 "params": {"name": "get_turbine", "arguments": {"turbine_id": "T-07"}}}
```

It answers with the same `id`. `"resultType": "complete"` in the answer means: this is all, nothing more follows.

1. Open `modules/08-mcp-and-a2a/starter/mcp_starter.py`. Write `check_claims`, then `handle`.
2. Run `pytest modules/08-mcp-and-a2a/starter -x` until all tests pass. The reference answer is `solution.py`.

**Check it worked:** all 11 tests pass.

Our own server (`src/fernhollow/mcp_server.py`) checks three more things: which web page a request comes from, whether the headers say the same as the message, and how long the message is. In one point yours is better: it checks the permission for each tool. Ours asks for one permission for all tools, which is enough while they only read.

### Task 08.3: Try to get in

**Cost:** Local | **Time:** 45 min

1. Run `pytest tests/test_mcp.py`. All tests pass. A yellow warning about `httpx2` is normal: you do not need to install anything. Then open that file and find `test_bad_tokens_get_401_and_a_hint_where_to_sign_in`. It tries nine bad callers.
2. Switch the audience check off. In `src/fernhollow/tokens.py`, change the `options` line to `options={"require": ["exp", "iss"], "verify_aud": False},` and run the tests again. Which one fails?
3. Undo it: `git restore src/fernhollow/tokens.py`. (No Git? Take the file out of the ZIP again.)

**Check it worked:** you can explain the attack. Somebody has a valid token for another app of your organisation, and without the audience check it opens your server too.

## Check yourself

1. What is the same for every server that speaks MCP?
2. A token is genuine, but it was made for another app. May it open your server?
3. You have one app with one agent. Do you need MCP?

<details>
<summary>Answers</summary>

1. How you ask which tools it has, and how you call one.
2. No. Otherwise everybody who can sign in anywhere in your organisation can use your tools.
3. No. A function in your code is simpler and safer.

</details>

## Common mistakes

- **Offering 80 tools.** The model gets lost. Offer a few that match real tasks.
- **Checking that a token is genuine, but not for whom it was made.** See task 08.3.

## Clean up

Stop the server with Ctrl+C. Nothing was deployed.

## Next

- **Go on:** in [module 09](../09-evaluation-and-safety/README.md) you measure whether all of this is safe enough to release.
- **For your second visit:** the [architect page](architect-depth.md), about what to do before you put such a server on the internet.
- **Optional:** [agents that talk to agents](a2a.md).
- **More to build:** the [challenges](CHALLENGES.md) of this module.
