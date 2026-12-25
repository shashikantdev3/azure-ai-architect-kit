"""Task 06.2: write the loop that turns a model into an agent.

Fill in the functions marked TODO, then run:

  pytest modules/06-tools-and-agents/starter -x

The reference answer is in solution.py. Try first.

A tool here is a dict:

  {"name": "get_turbine", "required": ["turbine_id"], "run": <function>}

A model is a function. You give it the messages so far, and it returns one of these:

  {"text": "The answer"}
  {"calls": [{"id": "1", "name": "get_turbine", "arguments": "{\"turbine_id\": \"T-07\"}"}]}
"""

from __future__ import annotations

import json  # noqa: F401  (you will need it for call_tool and run_loop)

STEP_LIMIT = "I could not finish this within my step limit."


def call_tool(tools: list[dict], name: str, arguments: str) -> dict:
    """TODO: run one tool and return {"result": ...} or {"error": "..."}. Never raise.

    Return an error when:
    - no tool has this name
    - arguments is not JSON, or not a JSON object
    - the argument names are not exactly the tool's "required" names
    - the tool itself raises (say that it failed; do not include the exception text)
    """
    raise NotImplementedError


def run_loop(model, tools: list[dict], question: str, max_steps: int = 5) -> dict:
    """TODO: ask the model until it answers. Return {"answer": str, "steps": list, "stopped": bool}.

    1. Start messages with {"role": "user", "content": question}.
    2. Call model(messages). If the reply has "text", return it with stopped=False.
    3. Otherwise append {"role": "assistant", "calls": reply["calls"]}. Then, for every call, run
       call_tool, add {"tool": name, "output": output} to steps, and append
       {"role": "tool", "id": call id, "content": the output as JSON text}.
    4. After max_steps calls to the model, return STEP_LIMIT as the answer with stopped=True.
    """
    raise NotImplementedError
