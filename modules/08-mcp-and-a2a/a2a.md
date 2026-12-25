# Module 08, second part: agents that talk to agents (A2A)

Optional, 30 minutes, costs nothing. Do [module 08](README.md) first.

MCP connects an agent to **tools**. A second standard, **A2A** (Agent2Agent), connects an agent to **another agent**, for example the one of a supplier. You send it a request, it works in its own way, and the result can come hours later. You need A2A only when somebody else runs an agent of their own. Between two parts of the same app, a function call is enough.

## The task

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

   Do not forget the comma between the two skills. `python -m json.tool modules/08-mcp-and-a2a/agent-card.json` tells you in which line something is wrong.

   </details>

3. Decide for each case: MCP server or A2A agent?
   - The parts supplier offers a price list that your agent can query.
   - The parts supplier offers an assistant that negotiates delivery dates and may take a day to answer.

**Check it worked:** the price list is a tool (MCP). The negotiation is another agent with its own state (A2A).

## Next

Back to [module 08](README.md), or on to [module 09](../09-evaluation-and-safety/README.md).
