"""Tests for Task 08.2.

  pytest modules/08-mcp-and-a2a/starter -q                        # tests your starter
  STARTER_IMPL=solution pytest modules/08-mcp-and-a2a/starter -q  # tests solution.py (CI)
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "mcp_starter"
)

GOOD = {"aud": "fleet-server", "iss": "our-tenant", "exp": 200, "scp": "read write"}


def status(turbine_id):
    if turbine_id != "T-07":
        raise ValueError(f"No turbine {turbine_id}")
    return {"status": "stopped"}


TOOLS = {
    "get_status": {
        "description": "Status of one turbine",
        "schema": {"type": "object"},
        "run": status,
        "permission": "read",
    },
    "stop_turbine": {
        "description": "Stop a turbine",
        "schema": {"type": "object"},
        "run": lambda: "stopped",
        "permission": "control",
    },
}


def ask(method, permissions=("read",), **params):
    message = {"jsonrpc": "2.0", "id": 5, "method": method, "params": params}
    reply = impl.handle(TOOLS, set(permissions), message)
    assert (reply["jsonrpc"], reply["id"]) == ("2.0", 5)
    return reply


def test_a_good_token_gives_its_permissions():
    assert impl.check_claims(GOOD, "fleet-server", "our-tenant", now=100) == {"read", "write"}


def test_an_app_token_uses_roles():
    claims = {k: v for k, v in GOOD.items() if k != "scp"} | {"roles": ["read"]}
    assert impl.check_claims(claims, "fleet-server", "our-tenant", now=100) == {"read"}


@pytest.mark.parametrize(
    "claims",
    [
        GOOD | {"aud": "another-server"},
        GOOD | {"iss": "another-tenant"},
        GOOD | {"exp": 100},
        {"scp": "read"},
    ],
)
def test_other_tokens_are_denied(claims):
    with pytest.raises(impl.Denied):
        impl.check_claims(claims, "fleet-server", "our-tenant", now=100)


def test_the_list_shows_only_what_the_caller_may_use():
    tools = ask("tools/list")["result"]["tools"]
    assert tools == [
        {
            "name": "get_status",
            "description": "Status of one turbine",
            "inputSchema": {"type": "object"},
        }
    ]
    assert len(ask("tools/list", ("read", "control"))["result"]["tools"]) == 2


def test_a_call_returns_text():
    result = ask("tools/call", name="get_status", arguments={"turbine_id": "T-07"})["result"]
    assert (result["resultType"], result["isError"]) == ("complete", False)
    assert result["content"] == [{"type": "text", "text": "{'status': 'stopped'}"}]


def test_a_failed_tool_is_a_result_that_the_model_can_read():
    result = ask("tools/call", name="get_status", arguments={"turbine_id": "T-99"})["result"]
    assert result["isError"] is True
    assert result["content"][0]["text"] == "No turbine T-99"


def test_a_forbidden_tool_looks_like_an_unknown_tool():
    forbidden = ask("tools/call", name="stop_turbine", arguments={})["error"]
    unknown = ask("tools/call", name="fly_away", arguments={})["error"]
    assert forbidden["code"] == unknown["code"] == -32602
    assert forbidden["message"].replace("stop_turbine", "") == unknown["message"].replace(
        "fly_away", ""
    )


def test_an_unknown_method():
    assert ask("resources/list")["error"]["code"] == -32601
