"""Check an MCP server before a low-code agent uses it, and describe our services for a connector.

The numbers and the schema problems come from Microsoft Learn, read on 25 December 2026. The
links are in modules/16-bridge-to-low-code. Nothing here talks to Copilot Studio.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from itertools import count

import httpx

from . import __version__
from .mcp_client import McpError
from .mcp_server import OLDER_VERSIONS

MAX_TOOLS, GOOD_TOOLS = 128, 30
MAX_BYTES = 5_000_000  # one connector answer: 5 MB
MAX_SECONDS = 120  # one tool call
# What Copilot Studio asked for in a public report of 1 December 2026. Microsoft does not say it.
REPORTED_VERSION = "2024-11-05"


class OlderClient:
    """An MCP client that opens with `initialize`, as all clients did before 2026-07-28."""

    def __init__(
        self,
        url: str,
        http: httpx.Client | None = None,
        token: Callable[[], str] | None = None,
        version: str = REPORTED_VERSION,
    ) -> None:
        self.url = url
        self.version = version
        self._http = http or httpx.Client(timeout=MAX_SECONDS)
        self._token = token
        self._ids = count(1)
        self._headers = {"Accept": "application/json, text/event-stream"}

    def _post(self, message: dict) -> httpx.Response:
        headers = dict(self._headers)
        if self._token:
            headers["Authorization"] = f"Bearer {self._token()}"
        try:
            return self._http.post(self.url, json={"jsonrpc": "2.0"} | message, headers=headers)
        except httpx.HTTPError as err:
            raise McpError(f"No answer from {self.url}: {type(err).__name__}") from err

    def request(self, method: str, **params) -> dict:
        message_id = next(self._ids)
        response = self._post({"id": message_id, "method": method, "params": params})
        for reply in _messages(response):
            if isinstance(reply.get("error"), str):  # refused before the message was read
                raise McpError(f"HTTP {response.status_code}: {reply['error']}")
            error = reply.get("error")
            if isinstance(error, dict):
                raise McpError(f"HTTP {response.status_code}: {error.get('message')}")
            if reply.get("id") == message_id:
                if "mcp-session-id" in response.headers:
                    self._headers["Mcp-Session-Id"] = response.headers["mcp-session-id"]
                return reply.get("result") or {}
        raise McpError(f"HTTP {response.status_code}, and no usable answer")

    def open(self) -> dict:
        """Say hello, agree on a version, confirm."""
        info = {"name": "fernhollow-lowcode-check", "version": __version__}
        hello = self.request(
            "initialize", protocolVersion=self.version, capabilities={}, clientInfo=info
        )
        self.version = hello.get("protocolVersion", "")
        if self.version not in (*OLDER_VERSIONS, REPORTED_VERSION):
            raise McpError(f"The server offers version {self.version!r}, which we do not know")
        if self.version >= "2025-06-18":  # the first version that knows this header
            self._headers["MCP-Protocol-Version"] = self.version
        self._post({"method": "notifications/initialized"})
        return hello

    def list_tools(self) -> list[dict]:
        page = self.request("tools/list")
        tools = list(page.get("tools") or [])
        while page.get("nextCursor"):
            if len(tools) > 10 * MAX_TOOLS:
                raise McpError("The tool list has no end")
            page = self.request("tools/list", cursor=page["nextCursor"])
            if not page.get("tools"):
                break
            tools += page["tools"]
        return tools

    def call_tool(self, name: str, arguments: dict) -> dict:
        return self.request("tools/call", name=name, arguments=arguments)


def _messages(response: httpx.Response) -> list[dict]:
    """The answer is one JSON object, or a short event stream with one object per `data:` line."""
    lines = [response.text]
    if response.headers.get("content-type", "").startswith("text/event-stream"):
        lines = [line[5:] for line in response.text.splitlines() if line.startswith("data:")]
    found = []
    for line in lines:
        try:
            found.append(json.loads(line))
        except ValueError:
            continue
    return [message for message in found if isinstance(message, dict)]


# --- what a tool list must look like ----------------------------------------------------------


def _parts(schema: object, path: str = "", words: str = "") -> Iterator[tuple[str, dict, str]]:
    """Every part of a schema: a readable name such as `filter.status`, the part, its words.

    A part without words of its own, such as one entry of a list, gets the words around it.
    """
    if not isinstance(schema, dict):
        return
    words = schema.get("description") or words
    yield path or "the input", schema, words
    for name, child in (schema.get("properties") or {}).items():
        yield from _parts(child, f"{path}.{name}" if path else name)
    for key in ("items", "additionalProperties", "not"):
        yield from _parts(schema.get(key), path, words)
    for key in ("anyOf", "oneOf", "allOf"):
        for child in schema.get(key) or []:
            yield from _parts(child, path, words)


def tool_problems(tool: dict) -> list[str]:
    """What the known-issues list of Copilot Studio says about this tool. Empty is good."""
    found = []
    if len((tool.get("description") or "").split()) < 5:
        found.append("the description is missing or too short: the agent chooses tools by it")
    for path, part, words in _parts(tool.get("inputSchema") or {}):
        if path != "the input" and not words:
            found.append(f"{path}: no description, so the agent has to guess what belongs there")
        if "$ref" in part:
            found.append(f"{path}: uses $ref, so the whole tool disappears from the list")
        if isinstance(part.get("type"), list):
            found.append(f"{path}: has several types, so the schema is cut off there")
        limit = part.get("exclusiveMinimum")
        if limit is not None and not isinstance(limit, bool):
            found.append(f"{path}: exclusiveMinimum is a number, which causes a format error")
        if not all(str(value) in words for value in part.get("enum") or []):
            found.append(f"{path}: the fixed values get lost, so name them in the description")
    return list(dict.fromkeys(found))  # each problem once, in order


UPPER, LOWER = ("maxLength", "maximum", "maxItems"), ("minLength", "minimum", "minItems")


def _compare(path: str, old: dict, new: dict, breaks: list[str], test_again: list[str]) -> None:
    """What does a caller of the old input lose with the new one?"""
    if any(old.get(key) != new.get(key) for key in ("type", "anyOf", "oneOf", "$ref")):
        breaks.append(f"{path}: another type")
        return
    allowed = new.get("enum")
    if allowed and (not old.get("enum") or set(map(str, old["enum"])) - set(map(str, allowed))):
        breaks.append(f"{path}: fewer values are allowed")
    stricter = [key for key in UPPER if key in new and new[key] < old.get(key, float("inf"))]
    stricter += [key for key in LOWER if key in new and new[key] > old.get(key, float("-inf"))]
    if "pattern" in new and new["pattern"] != old.get("pattern"):
        stricter.append("pattern")
    breaks += [f"{path}: another limit ({key})" for key in stricter]
    if old.get("description") != new.get("description"):
        test_again.append(f"{path}: new description, so the agent may choose differently")
    if isinstance(old.get("items"), dict) and isinstance(new.get("items"), dict):
        _compare(f"{path}[]", old["items"], new["items"], breaks, test_again)
    fields, new_fields = old.get("properties") or {}, new.get("properties") or {}
    for name, field in fields.items():
        if name in new_fields:
            _compare(f"{path}.{name}", field, new_fields[name], breaks, test_again)
        else:
            breaks.append(f"{path}.{name}: removed or renamed")
    needed = [name for name in new.get("required") or [] if name not in (old.get("required") or [])]
    breaks += [f"{path}.{name}: is required now" for name in needed]


def contract_changes(old: list[dict], new: list[dict]) -> tuple[list[str], list[str]]:
    """Compare a published tool list with a new one: (what breaks callers, what to test again)."""
    breaks, test_again = [], []
    after = {tool["name"]: tool for tool in new}
    for tool in old:
        name = tool["name"]
        if name not in after:
            breaks.append(f"{name}: removed or renamed")
            continue
        before, now = (
            (t.get("inputSchema") or {}) | {"description": t.get("description")}
            for t in (tool, after[name])
        )
        _compare(name, before, now, breaks, test_again)
    names = {tool["name"] for tool in old}
    test_again += [f"{tool['name']}: new tool" for tool in new if tool["name"] not in names]
    return breaks, test_again


# --- files for a custom connector -------------------------------------------------------------

LOGIN = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0"


def _connector(host: str, title: str, description: str, path: str, operation: dict) -> dict:
    return {
        "swagger": "2.0",  # custom connectors do not read OpenAPI 3
        "info": {"title": title, "description": description, "version": __version__},
        "host": host,
        "basePath": "/",
        "schemes": ["https"],
        "consumes": ["application/json"],
        "produces": ["application/json"],
        "paths": {path: {"post": operation}},
    }


def _sign_in(tenant: str, audience: str, permission: str) -> dict:
    """The user signs in. Connectors cannot use the app-only flow (client credentials)."""
    scope, login = f"api://{audience}/{permission}", LOGIN.format(tenant=tenant)
    return {
        "securityDefinitions": {
            "entra": {
                "type": "oauth2",
                "flow": "accessCode",
                "authorizationUrl": f"{login}/authorize",
                "tokenUrl": f"{login}/token",
                "scopes": {scope: "Use this service as the signed-in user"},
            }
        },
        "security": [{"entra": [scope]}],
    }


def mcp_connector(host: str, sign_in: tuple[str, str, str] | None = None) -> dict:
    """`sign_in` is (tenant ID, client ID of the server, permission)."""
    operation = {
        "summary": "Fernhollow technician tools",
        "description": "Turbine status, spare parts and manuals for wind turbine technicians.",
        "operationId": "InvokeMCP",
        "x-ms-agentic-protocol": "mcp-streamable-1.0",
        "responses": {"200": {"description": "Success"}},
    }
    about = "Read-only tools: turbine status, spare parts and manuals."
    connector = _connector(host, "Fernhollow technician tools", about, "/mcp", operation)
    return connector | (_sign_in(*sign_in) if sign_in else {})


# The API describes its fields for programmers. An agent needs sentences.
WORDS = {
    "question": "The full question of the user, in one or two sentences",
    "answer": "The answer. Numbers in square brackets point to the citations",
    "citations": "The documents that the answer is based on",
    "number": "The number that the answer uses for this source",
    "title": "Title of the document",
    "source": "File name of the document",
    "section": "Section inside the document",
    "model": "The model that wrote the answer",
    "latency_ms": "How long the answer took, in milliseconds",
}
NO_WORDS = "TODO: describe this field"  # a new field of the API that nobody described yet


def _plain(schema: object, definitions: dict) -> object:
    """Copy a schema with every `$ref` replaced by what it points to, and with words added."""
    if isinstance(schema, list):
        return [_plain(item, definitions) for item in schema]
    if not isinstance(schema, dict):
        return schema
    if "$ref" in schema:
        return _plain(definitions[schema["$ref"].rsplit("/", 1)[-1]], definitions)
    choices = [choice for choice in schema.get("anyOf", []) if choice != {"type": "null"}]
    if len(choices) == 1:  # an optional field: version 2 has no way to say "or nothing"
        rest = {key: value for key, value in schema.items() if key not in ("anyOf", "default")}
        return _plain(rest | choices[0], definitions)
    copy = {key: _plain(value, definitions) for key, value in schema.items() if key != "title"}
    if isinstance(schema.get("properties"), dict):
        copy["properties"] = {}
        for name, child in schema["properties"].items():
            words = WORDS.get(name) or child.get("description") or NO_WORDS
            label = {"x-ms-summary": name.replace("_", " ").capitalize(), "description": words}
            copy["properties"][name] = _plain(child, definitions) | label
    return copy


def api_connector(openapi: dict, host: str, sign_in: tuple[str, str, str] | None = None) -> dict:
    """Turn the API's own OpenAPI 3 description into the version 2 that connectors read."""
    definitions = openapi["components"]["schemas"]
    chat = openapi["paths"]["/api/chat"]["post"]
    question = chat["requestBody"]["content"]["application/json"]["schema"]
    answer = chat["responses"]["200"]["content"]["application/json"]["schema"]
    operation = {
        "summary": "Ask the Fernhollow manuals",
        "description": (
            "Answers a question about turbine maintenance, safety procedures and policies, with "
            "sources. Use it for how-to and policy questions, not for the status of a turbine."
        ),
        "operationId": "AskManuals",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": _plain(question, definitions),
            }
        ],
        "responses": {
            "200": {"description": "The answer", "schema": _plain(answer, definitions)},
            "400": {"description": "The question cannot be answered as it is"},
            "422": {"description": "The question is missing, empty or too long"},
            "429": {"description": "The model is busy. Wait a moment and ask again"},
            "502": {"description": "The model is not available"},
        },
    }
    about = "Answers from the Fernhollow manuals and policies, with sources."
    connector = _connector(host, "Fernhollow Assist", about, "/api/chat", operation)
    return connector | (_sign_in(*sign_in) if sign_in else {})
