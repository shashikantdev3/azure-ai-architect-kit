"""Module 16: older MCP clients, tool lists that a low-code agent can use, connector files."""

import json
import subprocess
import sys
import time
from pathlib import Path

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from fernhollow.lowcode import (
    OlderClient,
    api_connector,
    contract_changes,
    mcp_connector,
    tool_problems,
)
from fernhollow.mcp_client import McpClient, McpError
from fernhollow.mcp_server import META, VERSION, create_mcp_app, describe
from fernhollow.technician import technician_tools
from fernhollow.tokens import EntraTokenChecker

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "modules" / "16-bridge-to-low-code"
TENANT, SERVER = "tenant-1", "app-1"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def http():
    return TestClient(create_mcp_app(technician_tools(), older_clients=True))


# --- older clients ---------------------------------------------------------------------------


def test_an_older_client_can_open_list_and_call(http):
    client = OlderClient("/mcp", http)
    assert client.open()["protocolVersion"] == "2025-11-25"
    assert {"get_turbine", "find_parts"} <= {tool["name"] for tool in client.list_tools()}
    result = client.call_tool("get_turbine", {"turbine_id": "T-07"})
    assert result["structuredContent"]["result"]["fault_code"] == "Y-310"
    assert "resultType" not in result
    assert client.call_tool("get_turbine", {"turbine_id": "T-99"})["isError"] is True


def test_the_server_agrees_on_a_version_both_sides_know(http):
    assert OlderClient("/mcp", http, version="2025-06-18").open()["protocolVersion"] == "2025-06-18"
    assert OlderClient("/mcp", http, version="1999-01-01").open()["protocolVersion"] == "2025-11-25"


def test_the_messages_that_a_public_report_shows_for_copilot_studio(http):
    """It asks for a version from 2024, starts to count at 0 and never sends a version header."""
    http.headers["Accept"] = "application/json,text/event-stream"
    client = {"name": "McpToolsListClient", "version": "1.0.0"}
    params = {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": client}
    message = {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": params}
    hello = http.post("/mcp", json=message)
    assert (hello.status_code, hello.json()["id"]) == (200, 0)
    assert hello.json()["result"]["protocolVersion"] == "2025-11-25"
    done = http.post("/mcp", json={"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert (done.status_code, done.content) == (202, b"")
    listed = http.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert len(listed.json()["result"]["tools"]) == len(technician_tools())


def test_errors_for_older_clients_come_with_http_200(http):
    """HTTP 404 would tell them that their session is gone."""
    for method, code in (("resources/list", -32601), ("tools/call", -32602)):
        reply = http.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method})
        assert (reply.status_code, reply.json()["error"]["code"]) == (200, code)


def test_odd_messages_get_a_clear_refusal_and_never_http_500(http):
    ask = {"jsonrpc": "2.0", "id": 1, "method": "tools/call"}
    for name in ([], {}, None, 7):
        reply = http.post("/mcp", json=ask | {"params": {"name": name}})
        assert (reply.status_code, reply.json()["error"]["code"]) == (200, -32602)
    for raw in ('{"id": NaN, "method": "ping"}', '{"id": [1], "method": "ping"}', "[" * 60_000):
        assert http.post("/mcp", content=raw).status_code == 400


def test_a_server_with_an_unknown_version_is_refused():
    def answer(request):
        reply = {"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "1999-01-01"}}
        return httpx.Response(200, json=reply)

    client = OlderClient("http://x/mcp", httpx.Client(transport=httpx.MockTransport(answer)))
    with pytest.raises(McpError, match="1999-01-01"):
        client.open()


def test_small_messages_of_older_clients(http):
    note = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    reply = http.post("/mcp", json=note)
    assert (reply.status_code, reply.content) == (202, b"")
    assert http.post("/mcp", json=note | {"id": 1, "method": "ping"}).json()["result"] == {}
    old = {"MCP-Protocol-Version": "1999-01-01"}
    assert http.post("/mcp", json=note, headers=old).status_code == 400
    assert http.post("/mcp", json={"jsonrpc": "2.0", "id": 1}).status_code == 400


def test_newer_clients_keep_their_strict_rules(http):
    assert len(McpClient("/mcp", http).list_tools()) == len(technician_tools())
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    no_method = http.post("/mcp", json=body, headers={"MCP-Protocol-Version": VERSION})
    assert no_method.status_code == 400
    body["params"] = {"_meta": {f"{META}protocolVersion": VERSION}}
    assert http.post("/mcp", json=body).status_code == 400


def test_without_the_switch_an_older_client_is_refused():
    strict = TestClient(create_mcp_app(technician_tools()))
    with pytest.raises(McpError, match="HTTP 400: .*2026-07-28 only"):
        OlderClient("/mcp", strict).open()


def token(**changes) -> str:
    claims = {
        "aud": SERVER,
        "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
        "exp": int(time.time()) + 600,
        "scp": "read",
    }
    return jwt.encode(claims | changes, KEY, algorithm="RS256")


V1 = {"aud": f"api://{SERVER}", "iss": f"https://sts.windows.net/{TENANT}/", "ver": "1.0"}


def test_the_older_way_in_has_the_same_lock(caplog):
    caplog.set_level("INFO", logger="fernhollow.mcp")
    checker = EntraTokenChecker(TENANT, SERVER, "read", key_for=lambda _: KEY.public_key())
    app = create_mcp_app(technician_tools(), tokens=checker, older_clients=True)
    secure = TestClient(app)
    assert OlderClient("/mcp", secure, token=token).open()
    for bad in ({"aud": "another-app"}, V1):
        with pytest.raises(McpError, match="HTTP 401"):
            OlderClient("/mcp", secure, token=lambda bad=bad: token(**bad)).open()
    with pytest.raises(McpError, match="HTTP 403"):
        OlderClient("/mcp", secure, token=lambda: token(scp="profile")).open()
    with pytest.raises(McpError, match="HTTP 401: Send a valid access token"):
        OlderClient("/mcp", secure).open()
    refused = [r.getMessage() for r in caplog.records if r.getMessage().startswith("40")]
    reasons = ("InvalidAudienceError", "InvalidIssuerError", "permission 'read'", "Send an access")
    assert len(refused) == 4
    assert all(reason in line for reason, line in zip(reasons, refused, strict=True)), refused
    assert "eyJ" not in " ".join(refused)  # never a token


def test_the_log_shows_who_calls_but_not_what_they_ask(http, caplog):
    caplog.set_level("INFO", logger="fernhollow.mcp")
    client = OlderClient("/mcp", http)
    client.open()
    client.call_tool("find_parts", {"query": "yaw motor"})
    McpClient("/mcp", http).list_tools()
    lines = [record.getMessage() for record in caplog.records if record.name == "fernhollow.mcp"]
    assert lines[0] == "'initialize' version '2024-11-05' program 'fernhollow-lowcode-check'"
    assert lines[-1] == "'tools/list' version '2026-07-28' program 'fernhollow-agent'"
    assert lines[2].startswith("'tools/call find_parts'")
    assert "yaw" not in " ".join(lines)
    http.post("/mcp", json={"id": 1, "method": "x\nfake line" + "y" * 500})
    assert "\n" not in caplog.records[-1].getMessage()
    assert len(caplog.records[-1].getMessage()) < 200


def test_event_streams_and_sessions_of_other_servers():
    seen = []

    def server(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append(request.headers.get("mcp-session-id"))
        if "id" not in body:
            return httpx.Response(202)
        result = {"protocolVersion": "2025-06-18"}
        if body["method"] == "tools/list":
            last = "cursor" in body["params"]
            result = {"tools": [{"name": "b" if last else "a"}]}
            result |= {} if last else {"nextCursor": "2"}
        text = json.dumps({"jsonrpc": "2.0", "id": body["id"], "result": result})
        headers = {"content-type": "text/event-stream", "mcp-session-id": "s-1"}
        return httpx.Response(200, headers=headers, text=f"event: message\ndata: {text}\n\n")

    client = OlderClient("http://x/mcp", httpx.Client(transport=httpx.MockTransport(server)))
    client.open()
    assert [tool["name"] for tool in client.list_tools()] == ["a", "b"]
    assert seen == [None, "s-1", "s-1", "s-1"]


# --- tool lists ------------------------------------------------------------------------------


class NoManuals:
    def retrieve(self, query):
        return []


LIVE = [describe(tool) for tool in technician_tools(NoManuals())]


def test_our_own_tools_have_no_known_problem():
    assert {tool["name"]: tool_problems(tool) for tool in LIVE if tool_problems(tool)} == {}
    assert len(LIVE) >= 3


def test_our_tools_do_not_break_the_published_list():
    """tools.json is what other teams have built on. If this fails, add instead of changing."""
    published = json.loads((MODULE / "tools.json").read_text(encoding="utf-8"))
    breaks, _ = contract_changes(published, LIVE)
    assert breaks == []


@pytest.mark.parametrize(
    ("part", "words"),
    [
        ({"$ref": "#/$defs/A", "description": "x"}, "disappears"),
        ({"type": ["string", "null"], "description": "x"}, "several types"),
        ({"type": "integer", "exclusiveMinimum": 0, "description": "x"}, "format error"),
        ({"type": "string", "enum": ["a", "b"], "description": "only a"}, "fixed values"),
        ({"type": "string"}, "no description"),
        ({"type": "array", "description": "x", "items": {"$ref": "#/$defs/A"}}, "disappears"),
        ({"description": "x", "anyOf": [{"type": ["string", "null"]}]}, "several types"),
        ({"description": "x", "properties": {"limit": {"type": "integer"}}}, "no description"),
        ({"description": None, "type": "string", "enum": ["a"]}, "fixed values"),
    ],
)
def test_known_problems_are_found(part, words):
    tool = {"name": "t", "description": "Find the parts of a turbine"}
    problems = tool_problems(tool | {"inputSchema": {"properties": {"field": part}}})
    assert all(problem.startswith("field") for problem in problems)
    assert words in problems[-1]
    assert len(problems) == (2 if part.get("description", "x") is None else 1)


def test_an_input_may_be_called_type_or_enum():
    text = {"type": "string", "description": "x"}
    schema = {"properties": {"type": text, "enum": text, "exclusiveMinimum": text}}
    tool = {"name": "t", "description": "Find the parts of a turbine", "inputSchema": schema}
    assert tool_problems(tool) == []


def test_words_around_a_list_or_an_optional_value_count():
    states = {"type": "string", "enum": ["open", "done"]}
    words = {"description": "Status: open or done"}
    fields = {
        "one": words | {"anyOf": [states, {"type": "null"}]},
        "many": words | {"type": "array", "items": states},
    }
    tool = {"name": "t", "description": "Find the parts of a turbine"}
    assert tool_problems(tool | {"inputSchema": {"properties": fields}}) == []


TEXT = {"type": "string", "description": "x", "maxLength": 80, "enum": ["a", "b"]}


@pytest.mark.parametrize(
    ("field", "expected"),
    [
        (TEXT | {"maxLength": 3}, "t.f: another limit (maxLength)"),
        (TEXT | {"minLength": 3}, "t.f: another limit (minLength)"),
        (TEXT | {"pattern": "^a"}, "t.f: another limit (pattern)"),
        (TEXT | {"enum": ["a"]}, "t.f: fewer values are allowed"),
        (TEXT | {"type": "integer"}, "t.f: another type"),
        (TEXT | {"maxLength": 99, "enum": ["a", "b", "c"]}, None),
        (TEXT | {"description": "y"}, None),
    ],
)
def test_changes_that_break_a_caller(field, expected):
    old, new = (
        [{"name": "t", "inputSchema": {"properties": {"f": part}}}] for part in (TEXT, field)
    )
    breaks, test_again = contract_changes(old, new)
    assert breaks == ([expected] if expected else [])
    assert bool(test_again) == (field["description"] == "y")


def test_changes_deep_inside_an_input_are_found():
    def tool(inner):
        rows = {"type": "array", "items": {"type": "object", "properties": inner}}
        return [{"name": "t", "inputSchema": {"properties": {"rows": rows}}}]

    breaks, _ = contract_changes(tool({"a": {"type": "string"}}), tool({"b": {"type": "string"}}))
    assert breaks == ["t.rows[].a: removed or renamed"]


def run(*args):
    command = [sys.executable, str(ROOT / "scripts" / "lowcode.py"), *map(str, args)]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False)


def test_the_exercise_and_its_solution():
    files = ("new-tools.json", "new-tools-solution.json")
    first, second = (
        run("check", MODULE / "starter" / name, "--contract", MODULE / "tools.json")
        for name in files
    )
    assert first.returncode == 1
    assert "8 to fix." in first.stdout
    assert "find_parts.query: removed or renamed" in first.stdout
    assert second.returncode == 0, second.stdout
    assert "TEST list_work_orders: new tool" in second.stdout


# --- connector files -------------------------------------------------------------------------

SIGN_IN = (TENANT, SERVER, "read")


@pytest.fixture
def api(stub_service):
    from app.main import create_app

    with TestClient(create_app(service=stub_service)) as client:
        yield client


def test_the_api_connector_matches_the_real_api(api):
    connector = api_connector(api.get("/openapi.json").json(), "my-app.example.com", SIGN_IN)
    assert connector["swagger"] == "2.0"
    assert "$ref" not in json.dumps(connector)
    operation = connector["paths"]["/api/chat"]["post"]
    question = operation["parameters"][0]["schema"]
    answer = operation["responses"]["200"]["schema"]
    assert question["required"] == ["question"]
    reply = api.post("/api/chat", json={"question": "How often is the gearbox oil changed?"})
    assert reply.status_code == 200
    assert set(reply.json()) == set(answer["properties"])
    source = answer["properties"]["citations"]["items"]["properties"]
    assert set(reply.json()["citations"][0]) == set(source)
    for field in (*question["properties"].values(), *answer["properties"].values()):
        assert len(field["description"]) > 10
    assert str(api.post("/api/chat", json={"question": ""}).status_code) in operation["responses"]


def test_a_new_optional_field_of_the_api_does_not_stop_the_connector(api):
    openapi = api.get("/openapi.json").json()
    optional = {"anyOf": [{"type": "string", "maxLength": 9}, {"type": "null"}], "default": None}
    openapi["components"]["schemas"]["ChatRequest"]["properties"]["new_one"] = optional
    connector = api_connector(openapi, "my-app.example.com")
    question = connector["paths"]["/api/chat"]["post"]["parameters"][0]["schema"]
    field = question["properties"]["new_one"]
    assert (field["type"], field["maxLength"]) == ("string", 9)
    assert "anyOf" not in json.dumps(connector)
    assert field["description"].startswith("TODO")
    assert question["required"] == ["question"]


def test_the_mcp_connector_has_the_marker_and_a_user_sign_in():
    connector = mcp_connector("mcp.example.com", SIGN_IN)
    assert connector["paths"]["/mcp"]["post"]["x-ms-agentic-protocol"] == "mcp-streamable-1.0"
    sign_in = connector["securityDefinitions"]["entra"]
    assert sign_in["flow"] == "accessCode"  # the app-only flow is not supported
    assert connector["security"] == [{"entra": ["api://app-1/read"]}]
    assert "secret" not in json.dumps(connector).lower()
    assert "security" not in mcp_connector("mcp.example.com")


def test_the_script_writes_a_connector(tmp_path):
    out = tmp_path / "api.json"
    done = run("connector", "api", "--host", "my-app.example.com", "--out", out)
    assert done.returncode == 0, done.stderr
    assert json.loads(out.read_text(encoding="utf-8"))["host"] == "my-app.example.com"
    assert "asks for no sign-in" in done.stderr
    assert run("connector", "api", "--host", "https://my-app.example.com").returncode == 2
    sign_in = ("--tenant", "t", "--server-app", "api://app-1")
    assert "without api://" in run("connector", "mcp", "--host", "x.example.com", *sign_in).stderr


def test_the_script_explains_wrong_input(tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_text('{"tools": [', encoding="utf-8")
    other = tmp_path / "other.json"
    other.write_text('{"tools": [{"title": "no name"}]}', encoding="utf-8")
    for target, words in ((tmp_path / "none.json", "path"), (broken, "JSON"), (other, "name")):
        done = run("check", target)
        assert done.returncode == 1
        assert done.stderr.startswith("STOP") and words in done.stderr
    assert "NAME=VALUE" in run("check", "http://127.0.0.1:1/mcp", "--call", "x", "T-07").stderr


def test_a_tool_list_without_an_end_is_refused():
    def answer(request):
        body = json.loads(request.content)
        tools = [{"name": f"t{n}", "inputSchema": {}} for n in range(100)]
        result = {"tools": tools, "nextCursor": "again"}
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": result})

    client = OlderClient("http://x/mcp", httpx.Client(transport=httpx.MockTransport(answer)))
    with pytest.raises(McpError, match="no end"):
        client.list_tools()
