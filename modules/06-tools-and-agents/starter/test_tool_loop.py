"""Tests for Task 06.2.

  pytest modules/06-tools-and-agents/starter -q                        # tests your starter
  STARTER_IMPL=solution pytest modules/06-tools-and-agents/starter -q  # tests solution.py (CI)
"""

import importlib
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "tool_loop_starter"
)


def broken():
    raise RuntimeError("secret connection details")


TOOLS = [
    {
        "name": "get_turbine",
        "required": ["turbine_id"],
        "run": lambda turbine_id: {"id": turbine_id, "status": "stopped"},
    },
    {"name": "broken", "required": [], "run": broken},
]
ASK = {"calls": [{"id": "1", "name": "get_turbine", "arguments": '{"turbine_id": "T-07"}'}]}


def test_call_tool_returns_the_result():
    output = impl.call_tool(TOOLS, "get_turbine", '{"turbine_id": "T-07"}')
    assert output == {"result": {"id": "T-07", "status": "stopped"}}


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("reset_turbine", "{}"),
        ("get_turbine", "T-07"),
        ("get_turbine", '["T-07"]'),
        ("get_turbine", "{}"),
        ("get_turbine", '{"turbine_id": "T-07", "force": true}'),
    ],
)
def test_call_tool_reports_problems_instead_of_raising(name, arguments):
    assert set(impl.call_tool(TOOLS, name, arguments)) == {"error"}


def test_call_tool_hides_internal_details():
    output = impl.call_tool(TOOLS, "broken", "{}")
    assert set(output) == {"error"} and "secret" not in output["error"]


def test_the_loop_gives_the_tool_result_to_the_model():
    seen = []

    def model(messages):
        seen.append(list(messages))
        return ASK if len(seen) == 1 else {"text": "T-07 is stopped."}

    result = impl.run_loop(model, TOOLS, "Is T-07 running?")
    assert result["answer"] == "T-07 is stopped." and result["stopped"] is False
    assert [step["tool"] for step in result["steps"]] == ["get_turbine"]
    assert [m["role"] for m in seen[1]] == ["user", "assistant", "tool"]
    assert json.loads(seen[1][-1]["content"])["result"]["status"] == "stopped"


def test_the_loop_runs_every_call_of_one_turn():
    two = {"calls": [ASK["calls"][0], {"id": "2", "name": "broken", "arguments": "{}"}]}
    replies = iter([two, {"text": "done"}])
    result = impl.run_loop(lambda messages: next(replies), TOOLS, "?")
    assert len(result["steps"]) == 2


def test_the_loop_stops_at_the_limit():
    calls = []

    def model(messages):
        calls.append(1)
        return ASK

    result = impl.run_loop(model, TOOLS, "?", max_steps=3)
    assert result["stopped"] is True and result["answer"] == impl.STEP_LIMIT
    assert len(calls) == 3
