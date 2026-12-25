"""A small agent: a model, a set of tools, and a loop with limits.

    question -> model -> tool calls -> run the tools -> model -> ... -> answer

The model only *asks* for a tool. This code decides whether the call is allowed, runs it and
sends the result back. Four limits keep the loop safe:

1. Arguments are checked against a schema before a tool runs.
2. A tool that changes something runs only when `approve` says yes.
3. The loop stops after `max_steps` model calls.
4. A tool error goes back to the model as data. It never crashes the loop or leaks a stack trace.

Frameworks such as Microsoft Agent Framework give you this loop ready-made. It is written out
here so that you can see what they do. See modules/06-tools-and-agents.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Protocol

from pydantic import BaseModel, ConfigDict, ValidationError

from .fleet import NotFound

log = logging.getLogger("fernhollow.agent")

MAX_RESULT_CHARS = 6000
STEP_LIMIT_ANSWER = (
    "I could not finish this within my step limit. Please ask a smaller question, "
    "or contact the engineering duty manager."
)


class ToolProblem(Exception):
    """The tool answered, but it could not help. The message goes to the model."""


class ToolArgs(BaseModel):
    """Base for tool arguments: unknown names are an error, not something to ignore."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


@dataclass(frozen=True)
class Tool:
    name: str
    description: str  # the model reads this to decide when to use the tool
    args: type[ToolArgs]
    run: Callable[..., object]
    writes: bool = False  # True when the tool changes something outside this process

    def spec(self) -> dict:
        """The tool as the chat completions API wants it."""
        schema = self.args.model_json_schema()
        schema.pop("title", None)
        function = {"name": self.name, "description": self.description, "parameters": schema}
        return {"type": "function", "function": function}


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: str  # JSON text, exactly as the model wrote it


@dataclass
class ModelTurn:
    text: str = ""
    calls: list[ToolCall] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=dict)
    model: str = ""


class ToolModel(Protocol):
    def turn(self, messages: list[dict], tools: list[dict]) -> ModelTurn: ...


Approver = Callable[[Tool, dict], bool]


@dataclass
class Step:
    tool: str
    arguments: dict | str
    result: dict
    ms: int


@dataclass
class AgentRun:
    question: str
    answer: str
    status: str  # "answered" or "step_limit"
    steps: list[Step] = field(default_factory=list)
    model_calls: int = 0
    usage: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def run_tool(tools: dict[str, Tool], call: ToolCall, approve: Approver | None) -> Step:
    """Check and run one tool call. Always returns a Step; problems become {"error": ...}."""
    start = time.perf_counter()
    arguments: dict | str = call.arguments
    tool = tools.get(call.name)
    if tool is None:
        result: dict = {"error": f"There is no tool '{call.name}'."}
    else:
        try:
            checked = tool.args.model_validate_json(call.arguments or "{}")
            arguments = checked.model_dump()
            if tool.writes and not (approve and approve(tool, arguments)):
                result = {"error": "A person did not approve this action. Do not try it again."}
            else:
                result = {"result": tool.run(**arguments)}
        except ValidationError as err:
            problems = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in err.errors()]
            result = {"error": "Wrong arguments. " + "; ".join(problems)}
        except (NotFound, ToolProblem) as err:
            result = {"error": str(err)}
        except Exception:  # the model must not see internal details
            log.exception("Tool %s failed", call.name)
            result = {"error": f"The tool '{call.name}' failed. Tell the user it is unavailable."}
    return Step(call.name, arguments, result, int((time.perf_counter() - start) * 1000))


def run_agent(
    model: ToolModel,
    tools: list[Tool],
    question: str,
    *,
    system: str,
    max_steps: int = 6,
    approve: Approver | None = None,
) -> AgentRun:
    by_name = {tool.name: tool for tool in tools}
    specs = [tool.spec() for tool in tools]
    messages: list[dict] = [
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ]
    run = AgentRun(question, STEP_LIMIT_ANSWER, "step_limit")
    for _ in range(max_steps):
        turn = model.turn(messages, specs)
        run.model_calls += 1
        for key in ("prompt_tokens", "completion_tokens"):
            run.usage[key] = run.usage.get(key, 0) + turn.usage.get(key, 0)
        if not turn.calls:
            run.answer, run.status = turn.text.strip(), "answered"
            return run
        messages.append(
            {
                "role": "assistant",
                "content": turn.text or None,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {"name": call.name, "arguments": call.arguments},
                    }
                    for call in turn.calls
                ],
            }
        )
        for call in turn.calls:
            step = run_tool(by_name, call, approve)
            run.steps.append(step)
            content = json.dumps(step.result, ensure_ascii=False)[:MAX_RESULT_CHARS]
            messages.append({"role": "tool", "tool_call_id": call.id, "content": content})
    return run
