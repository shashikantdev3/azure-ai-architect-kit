"""The MCP server and client talk to each other in memory; tokens are signed with a test key."""

import json
import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from fernhollow.agent import Tool, ToolArgs, ToolProblem, run_agent
from fernhollow.agent_models import StubToolChat
from fernhollow.mcp_client import McpClient, McpError, remote_tools
from fernhollow.mcp_server import META, VERSION, create_mcp_app
from fernhollow.technician import technician_tools
from fernhollow.tokens import EntraTokenChecker

TENANT, AUDIENCE = "tenant-1", "app-1"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def http():
    return TestClient(create_mcp_app(technician_tools()))


def message(method="tools/list", version=VERSION, **params):
    meta = {f"{META}protocolVersion": version, f"{META}clientCapabilities": {}}
    body = {"jsonrpc": "2.0", "id": 7, "method": method, "params": params | {"_meta": meta}}
    headers = {"MCP-Protocol-Version": version, "Mcp-Method": method}
    if "name" in params:
        headers["Mcp-Name"] = params["name"]
    return {"json": body, "headers": headers}


def test_discover_list_and_call(http):
    client = McpClient("/mcp", http)
    assert client.request("server/discover")["supportedVersions"] == [VERSION]
    tools = {tool["name"]: tool for tool in client.list_tools()}
    assert {"get_turbine", "find_parts"} <= set(tools)
    assert tools["get_turbine"]["annotations"] == {"readOnlyHint": True}
    assert tools["get_turbine"]["inputSchema"]["required"] == ["turbine_id"]
    assert client.call_tool("get_turbine", {"turbine_id": "T-07"})["fault_code"] == "Y-310"


def test_the_log_names_the_tool_and_never_the_arguments(http, caplog):
    with caplog.at_level("INFO", logger="fernhollow.mcp"):
        McpClient("/mcp", http).call_tool("find_parts", {"query": "yaw motor"})
    assert caplog.messages[-1].startswith("'tools/call find_parts'")
    assert "yaw motor" not in caplog.text


def test_a_tool_error_is_a_result_not_a_protocol_error(http):
    with pytest.raises(ToolProblem, match="No turbine 'T-99'"):
        McpClient("/mcp", http).call_tool("get_turbine", {"turbine_id": "T-99"})
    request = message("tools/call", name="get_turbine", arguments={"turbine_id": "all"})
    reply = http.post("/mcp", **request)
    assert reply.status_code == 200
    assert reply.json()["result"]["isError"] is True


def test_our_agent_can_use_the_remote_tools(http):
    tools = remote_tools(McpClient("/mcp", http), {"get_turbine", "find_parts"})
    run = run_agent(StubToolChat(), tools, "Is there a yaw motor for T-07?", system="rules")
    assert [step.tool for step in run.steps] == ["get_turbine", "find_parts"]
    assert "FH-YAW-MOT-02" in run.answer


def test_only_listed_remote_tools_are_used(http):
    assert [t.name for t in remote_tools(McpClient("/mcp", http), {"find_parts"})] == ["find_parts"]


@pytest.mark.parametrize(
    ("change", "status", "code"),
    [
        ({"Mcp-Method": "tools/call"}, 400, -32020),
        ({"MCP-Protocol-Version": "2025-11-25"}, 400, -32020),
        ({"Mcp-Method": ""}, 400, -32020),
    ],
)
def test_headers_must_match_the_body(http, change, status, code):
    request = message()
    request["headers"] |= change
    reply = http.post("/mcp", **request)
    assert (reply.status_code, reply.json()["error"]["code"]) == (status, code)
    assert reply.json()["id"] == 7


def test_the_name_header_may_be_base64_and_must_match(http):
    request = message("tools/call", name="find_parts", arguments={"query": "filter"})
    request["headers"]["Mcp-Name"] = "=?base64?ZmluZF9wYXJ0cw==?="
    assert http.post("/mcp", **request).status_code == 200
    request["headers"]["Mcp-Name"] = "get_turbine"
    assert http.post("/mcp", **request).json()["error"]["code"] == -32020


def test_unknown_version_method_and_tool(http):
    old = http.post("/mcp", **message(version="1900-01-01"))
    assert old.status_code == 400
    assert old.json()["error"]["data"] == {"supported": [VERSION], "requested": "1900-01-01"}
    missing = http.post("/mcp", **message("resources/list"))
    assert (missing.status_code, missing.json()["error"]["code"]) == (404, -32601)
    with pytest.raises(McpError, match="Unknown tool: reset"):
        McpClient("/mcp", http).call_tool("reset", {})


def test_bad_bodies(http):
    assert http.post("/mcp", content=b"{").json()["error"]["code"] == -32700
    assert http.post("/mcp", json=[1]).json()["error"]["code"] == -32600
    assert http.post("/mcp", content=b" " * 70_000).status_code == 413
    no_meta = message()
    del no_meta["json"]["params"]["_meta"]
    assert http.post("/mcp", **no_meta).json()["error"]["code"] == -32602
    assert http.get("/mcp").status_code == 405


def test_a_web_page_cannot_call_the_local_server(http):
    request = message()
    request["headers"]["Origin"] = "https://evil.example"
    assert http.post("/mcp", **request).status_code == 403


def test_a_write_tool_is_refused_at_start():
    write = Tool("stop_turbine", "Stops it", ToolArgs, dict, writes=True)
    with pytest.raises(ValueError, match="read-only"):
        create_mcp_app([write])


# --- tokens ---------------------------------------------------------------------------------


def token(key=KEY, algorithm="RS256", **changes) -> str:
    claims = {
        "aud": AUDIENCE,
        "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
        "exp": int(time.time()) + 600,
        "oid": "user-1",
        "scp": "read profile",
    }
    claims = {k: v for k, v in (claims | changes).items() if v is not None}
    return jwt.encode(claims, key, algorithm=algorithm)


@pytest.fixture
def secure():
    checker = EntraTokenChecker(TENANT, AUDIENCE, "read", key_for=lambda _: KEY.public_key())
    app = create_mcp_app(technician_tools(), tokens=checker, public_url="https://mcp.example")
    return TestClient(app)


def status(secure, authorization):
    request = message()
    if authorization:
        request["headers"]["Authorization"] = authorization
    return secure.post("/mcp", **request)


def test_a_good_token_works(secure):
    assert McpClient("/mcp", secure, token=token).list_tools()
    app_token = token(scp=None, roles=["read"])
    assert status(secure, f"Bearer {app_token}").status_code == 200


OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.mark.parametrize(
    "bad",
    [
        pytest.param(None, id="no-token"),
        pytest.param("Basic abc", id="another-scheme"),
        pytest.param("Bearer not-a-token", id="not-a-token"),
        pytest.param("Bearer " + token(aud="another-app"), id="made-for-another-app"),
        pytest.param("Bearer " + token(iss="https://evil.example"), id="another-issuer"),
        pytest.param("Bearer " + token(exp=int(time.time()) - 600), id="expired"),
        pytest.param("Bearer " + token(exp=None), id="never-expires"),
        pytest.param("Bearer " + token(key=OTHER_KEY), id="signed-by-somebody-else"),
        pytest.param("Bearer " + token(key="x" * 32, algorithm="HS256"), id="weak-algorithm"),
    ],
)
def test_bad_tokens_get_401_and_a_hint_where_to_sign_in(secure, bad):
    reply = status(secure, bad)
    assert reply.status_code == 401
    url = "https://mcp.example/.well-known/oauth-protected-resource/mcp"
    assert url in reply.headers["www-authenticate"]


def test_the_reason_for_a_401_is_in_the_log_and_not_in_the_reply(secure, caplog):
    caplog.set_level("INFO", logger="fernhollow.mcp")
    reply = status(secure, "Bearer " + token(exp=int(time.time()) - 600))
    assert reply.json() == {"error": "Send a valid access token for this server."}
    assert "ExpiredSignatureError" in caplog.text


def test_a_token_without_the_permission_gets_403(secure):
    reply = status(secure, "Bearer " + token(scp="profile"))
    assert reply.status_code == 403
    assert "insufficient_scope" in reply.headers["www-authenticate"]


def test_the_sign_in_hint_is_public(secure, http):
    path = "/.well-known/oauth-protected-resource/mcp"
    body = secure.get(path).json()
    assert body["resource"] == "https://mcp.example/mcp"
    assert body["authorization_servers"] == [f"https://login.microsoftonline.com/{TENANT}/v2.0"]
    assert http.get(path).status_code == 404
    assert json.dumps(body["scopes_supported"]) == '["api://app-1/read"]'
