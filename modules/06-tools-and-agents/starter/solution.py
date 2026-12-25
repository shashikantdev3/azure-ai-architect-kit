"""Reference answer for Task 06.2. The full version, with typed arguments and approval, is in
src/fernhollow/agent.py."""

from __future__ import annotations

import json

STEP_LIMIT = "I could not finish this within my step limit."


def call_tool(tools: list[dict], name: str, arguments: str) -> dict:
    tool = next((t for t in tools if t["name"] == name), None)
    if tool is None:
        return {"error": f"There is no tool '{name}'."}
    try:
        values = json.loads(arguments)
    except json.JSONDecodeError:
        return {"error": "The arguments are not valid JSON."}
    if not isinstance(values, dict) or set(values) != set(tool["required"]):
        return {"error": f"Send exactly these arguments: {', '.join(tool['required'])}."}
    try:
        return {"result": tool["run"](**values)}
    except Exception:  # the model must not see internal details
        return {"error": f"The tool '{name}' failed."}


def run_loop(model, tools: list[dict], question: str, max_steps: int = 5) -> dict:
    messages: list[dict] = [{"role": "user", "content": question}]
    steps: list[dict] = []
    for _ in range(max_steps):
        reply = model(messages)
        if "text" in reply:
            return {"answer": reply["text"], "steps": steps, "stopped": False}
        messages.append({"role": "assistant", "calls": reply["calls"]})
        for call in reply["calls"]:
            output = call_tool(tools, call["name"], call["arguments"])
            steps.append({"tool": call["name"], "output": output})
            messages.append({"role": "tool", "id": call["id"], "content": json.dumps(output)})
    return {"answer": STEP_LIMIT, "steps": steps, "stopped": True}
