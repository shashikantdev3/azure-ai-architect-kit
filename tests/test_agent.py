"""The agent loop, its limits, the technician tools and the tool-calling client."""

import json

import httpx
import pytest
from pydantic import Field

from fernhollow.agent import ModelTurn, Tool, ToolArgs, ToolCall, run_agent
from fernhollow.agent_models import StubToolChat, ToolChat
from fernhollow.fleet import NotFound, find_parts, get_turbine
from fernhollow.models import OpenAICompatibleClient
from fernhollow.technician import INSTRUCTIONS, technician_tools


class Script:
    """A model that replays a fixed list of turns and remembers what it was sent."""

    def __init__(self, *turns: ModelTurn) -> None:
        self.turns, self.seen = list(turns), []

    def turn(self, messages, tools):
        self.seen.append(json.loads(json.dumps(messages)))
        return self.turns.pop(0) if len(self.turns) > 1 else self.turns[0]


class StopArgs(ToolArgs):
    turbine_id: str = Field(pattern=r"^T-\d{2}$")


def call(name: str, arguments: object, call_id: str = "c1") -> ModelTurn:
    text = arguments if isinstance(arguments, str) else json.dumps(arguments)
    return ModelTurn(calls=[ToolCall(call_id, name, text)], usage={"prompt_tokens": 10})


def run(model, tools, **options):
    return run_agent(model, tools, "question", system="rules", **options)


def test_the_result_goes_back_to_the_model_and_usage_adds_up():
    model = Script(
        call("get_turbine", {"turbine_id": "T-07"}),
        ModelTurn(text="Y-310", usage={"prompt_tokens": 20, "completion_tokens": 3}),
    )
    result = run(model, technician_tools())
    assert (result.answer, result.status, result.model_calls) == ("Y-310", "answered", 2)
    assert result.usage == {"prompt_tokens": 30, "completion_tokens": 3}
    assistant, tool = model.seen[1][-2:]
    assert assistant["tool_calls"][0]["id"] == tool["tool_call_id"] == "c1"
    assert json.loads(tool["content"])["result"]["fault_code"] == "Y-310"


@pytest.mark.parametrize(
    ("turn", "message"),
    [
        (call("reset_turbine", {}), "no tool 'reset_turbine'"),
        (call("get_turbine", {"turbine_id": "all"}), "Wrong arguments. turbine_id"),
        (call("get_turbine", {"turbine_id": "T-07", "force": True}), "Wrong arguments. force"),
        (call("get_turbine", "{not json"), "Wrong arguments"),
        (call("get_turbine", {"turbine_id": "T-99"}), "No turbine 'T-99'"),
    ],
)
def test_problems_go_back_to_the_model_as_data(turn, message):
    result = run(Script(turn, ModelTurn(text="done")), technician_tools())
    assert message in result.steps[0].result["error"]
    assert result.status == "answered"


def test_a_crashing_tool_does_not_leak_details():
    def broken(turbine_id):
        raise RuntimeError("password=hunter2")

    tools = [Tool("stop", "Stop", StopArgs, broken)]
    result = run(Script(call("stop", {"turbine_id": "T-07"}), ModelTurn(text="sorry")), tools)
    assert "hunter2" not in json.dumps(result.to_dict())


def test_the_loop_stops_at_the_step_limit():
    result = run(
        Script(call("get_turbine", {"turbine_id": "T-07"})), technician_tools(), max_steps=3
    )
    assert (result.status, result.model_calls) == ("step_limit", 3)
    assert "could not finish" in result.answer


@pytest.mark.parametrize(("approve", "ran"), [(None, False), (False, False), (True, True)])
def test_a_tool_that_writes_needs_approval(approve, ran):
    stopped = []
    tools = [Tool("stop", "Stop", StopArgs, lambda turbine_id: stopped.append(turbine_id), True)]
    approver = None if approve is None else (lambda tool, arguments: approve)
    model = Script(call("stop", {"turbine_id": "T-07"}), ModelTurn(text="ok"))
    result = run(model, tools, approve=approver)
    assert stopped == (["T-07"] if ran else [])
    assert ("error" in result.steps[0].result) is not ran


def test_fleet_lookups():
    assert get_turbine("t-07")["fault_code"] == "Y-310"
    assert [p["number"] for p in find_parts("carbon brushes")] == ["FH-GEN-BRS-01"]
    assert find_parts("fh-yaw-sns-03")[0]["in_stock"] == 0
    with pytest.raises(NotFound):
        find_parts("sandwich")


def test_the_stub_agent_answers_a_two_part_question(stub_service):
    result = run_agent(
        StubToolChat(),
        technician_tools(stub_service),
        "Why is T-07 stopped, and do we have a yaw motor?",
        system=INSTRUCTIONS,
    )
    assert [s.tool for s in result.steps] == ["get_turbine", "find_parts", "search_manuals"]
    assert "Y-310" in result.answer and "FH-YAW-MOT-02" in result.answer
    assert "yaw-system-fault-codes.md" in result.answer


def test_tool_chat_sends_tools_and_reads_tool_calls():
    sent = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        function = {"name": "get_turbine", "arguments": '{"turbine_id": "T-07"}'}
        message = {"content": None, "tool_calls": [{"id": "a", "function": function}]}
        usage = {"prompt_tokens": 5, "completion_tokens": 2, "prompt_tokens_details": {"x": 1}}
        return httpx.Response(200, json={"choices": [{"message": message}], "usage": usage})

    http = httpx.Client(transport=httpx.MockTransport(handler))
    client = OpenAICompatibleClient("http://test/v1", "chat", "embed", 8, http=http)
    tool = next(tool for tool in technician_tools() if tool.name == "get_turbine")
    turn = ToolChat(client).turn([{"role": "user", "content": "hi"}], [tool.spec()])
    assert turn.calls == [ToolCall("a", "get_turbine", '{"turbine_id": "T-07"}')]
    assert turn.usage == {"prompt_tokens": 5, "completion_tokens": 2}
    parameters = sent["tools"][0]["function"]["parameters"]
    assert parameters["additionalProperties"] is False
    assert parameters["required"] == ["turbine_id"]
