"""A small MCP server: it offers the read-only technician tools to any MCP client.

Written by hand against the specification of 2026-07-28 so that you can see the protocol:
one HTTP endpoint, one JSON-RPC message per POST, and no session. It supports tools only (no
resources, prompts or streaming). For a real server use the official SDK. See
modules/08-mcp-and-a2a.

Clients before that version open with `initialize`. They get an answer only if you switch
`older_clients` on. See modules/16-bridge-to-low-code.
"""

from __future__ import annotations

import base64
import json
import logging

from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from . import __version__
from .agent import Tool, ToolCall, run_tool
from .tokens import EntraTokenChecker, ScopeError, TokenError

VERSION = "2026-07-28"
OLDER_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26")  # newest first
ABOUT = "Read-only facts about Fernhollow turbines, spare parts and manuals."
META = "io.modelcontextprotocol/"
MAX_BODY = 64_000
INVALID_PARAMS, UNKNOWN_METHOD = -32602, -32601
HEADER_MISMATCH, UNSUPPORTED_VERSION = -32020, -32022
NAME = "fernhollow-technician-tools"
log = logging.getLogger("fernhollow.mcp")
CACHE = {"ttlMs": 300_000, "cacheScope": "public"}


class RpcError(Exception):
    def __init__(self, status: int, code: int, message: str, data: dict | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.body = {"code": code, "message": message} | ({"data": data} if data else {})


def describe(tool: Tool) -> dict:
    function = tool.spec()["function"]
    return {
        "name": tool.name,
        "description": tool.description,
        "inputSchema": function["parameters"],
        "annotations": {"readOnlyHint": not tool.writes},
    }


def handle(tools: dict[str, Tool], method: str, params: dict) -> dict:
    """The three methods of this server. Nothing is remembered between two calls."""
    if method == "server/discover":
        return (
            {"supportedVersions": [VERSION], "capabilities": {"tools": {}}}
            | CACHE
            | {"instructions": ABOUT}
        )
    if method == "tools/list":
        return {"tools": [describe(tool) for tool in tools.values()]} | CACHE
    if method == "tools/call":
        name = params.get("name")
        if not isinstance(name, str) or name not in tools:
            raise RpcError(400, INVALID_PARAMS, f"Unknown tool: {name}")
        call = ToolCall("", name, json.dumps(params.get("arguments") or {}))
        result = run_tool(tools, call, approve=None).result
        failed = "error" in result
        text = result["error"] if failed else json.dumps(result, ensure_ascii=False)
        reply = {"content": [{"type": "text", "text": text}], "isError": failed}
        return reply if failed else reply | {"structuredContent": result}
    raise RpcError(404, UNKNOWN_METHOD, f"Method not found: {method}")


def check_request(headers, body: object) -> tuple[str, dict]:
    """Headers repeat parts of the body so that gateways can route. Both must agree."""
    if not isinstance(body, dict) or "id" not in body or not isinstance(body.get("method"), str):
        raise RpcError(400, -32600, "Send one JSON-RPC request with an id and a method.")
    params = body.get("params") or {}
    meta = params.get("_meta") if isinstance(params, dict) else None
    version = headers.get("mcp-protocol-version")
    if not version or not headers.get("mcp-method"):
        needs = f"Missing MCP headers. This server supports protocol version {VERSION} only."
        raise RpcError(400, HEADER_MISMATCH, needs)
    if not isinstance(meta, dict) or f"{META}clientCapabilities" not in meta:
        raise RpcError(400, INVALID_PARAMS, f"params._meta needs {META}clientCapabilities.")
    expected = {"mcp-protocol-version": meta.get(f"{META}protocolVersion")}
    expected["mcp-method"] = body["method"]
    if body["method"] == "tools/call":
        expected["mcp-name"] = params.get("name")
    for header, value in expected.items():
        if decode(headers.get(header)) != value:
            raise RpcError(400, HEADER_MISMATCH, f"Header {header} does not match the body.")
    if version != VERSION:
        data = {"supported": [VERSION], "requested": version}
        raise RpcError(400, UNSUPPORTED_VERSION, "Unsupported protocol version", data)
    return body["method"], params


def note(headers, body: object) -> None:
    """One log line per message: method, tool, version and program. Never the arguments."""
    if not isinstance(body, dict):
        return
    params = body.get("params") if isinstance(body.get("params"), dict) else {}
    meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
    program = params.get("clientInfo") or meta.get(f"{META}clientInfo")
    name = program.get("name") if isinstance(program, dict) else None
    version = headers.get("mcp-protocol-version") or params.get("protocolVersion")
    # %.60r: the caller wrote these texts, so keep them short and on one line.
    what = body.get("method")
    if what == "tools/call":
        what = f"tools/call {params.get('name')}"
    log.info("%.60r version %.60r program %.60r", what, version, name)


def is_older(headers, body: object) -> bool:
    """Newer clients name the method in a header and the version in `_meta`. Older ones never do."""
    if not isinstance(body, dict) or "mcp-method" in headers:
        return False
    params = body.get("params")
    meta = params.get("_meta") if isinstance(params, dict) else None
    newer = isinstance(meta, dict) and f"{META}protocolVersion" in meta
    return not newer and headers.get("mcp-protocol-version") != VERSION


def handle_older(tools: dict[str, Tool], headers, body: dict) -> dict | None:
    """One message from a client before 2026-07-28. None means: nothing to answer.

    The client says hello with `initialize` and confirms with a notification. After that it sends
    the same tools/list and tools/call. We remember nothing in between and hand out no session
    ID, which those versions allow. So any copy of the server can answer.
    """
    method, message_id = body.get("method"), body.get("id")
    version = headers.get("mcp-protocol-version", OLDER_VERSIONS[-1])
    if version not in OLDER_VERSIONS:
        data = {"supported": [VERSION, *OLDER_VERSIONS], "requested": version}
        raise RpcError(400, UNSUPPORTED_VERSION, "Unsupported protocol version", data)
    if not isinstance(method, str):
        raise RpcError(400, -32600, "Send one JSON-RPC message with a method.")
    if message_id is None:
        return None
    params = body.get("params") if isinstance(body.get("params"), dict) else {}
    try:
        if method == "initialize":
            wanted = params.get("protocolVersion")
            result = {
                "protocolVersion": wanted if wanted in OLDER_VERSIONS else OLDER_VERSIONS[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": NAME, "version": __version__},
                "instructions": ABOUT,
            }
        elif method == "ping":
            result = {}
        else:
            result = {k: v for k, v in handle(tools, method, params).items() if k not in CACHE}
    except RpcError as err:
        # HTTP 200 on purpose: for these clients 404 means "your session is gone, start again".
        return {"jsonrpc": "2.0", "id": message_id, "error": err.body}
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def decode(value: str | None) -> str | None:
    """Values that are not plain ASCII arrive as =?base64?...?=."""
    if value and value.startswith("=?base64?") and value.endswith("?="):
        try:
            return base64.b64decode(value[9:-2], validate=True).decode()
        except ValueError:
            return None
    return value


def create_mcp_app(
    tools: list[Tool],
    *,
    tokens: EntraTokenChecker | None = None,
    public_url: str = "http://127.0.0.1:8001",
    allowed_origins: tuple[str, ...] = (),
    older_clients: bool = False,
) -> FastAPI:
    if any(tool.writes for tool in tools):
        raise ValueError("This server is read-only. Do not add a tool that changes something.")
    by_name = {tool.name: tool for tool in tools}
    app = FastAPI(title="Fernhollow MCP server", docs_url=None, redoc_url=None, openapi_url=None)
    metadata_path = "/.well-known/oauth-protected-resource/mcp"

    scope = f"api://{tokens.audience}/{tokens.permission}" if tokens else ""

    def refuse(status: int, message: str, error: str) -> Response:
        challenge = f'Bearer error="{error}", resource_metadata="{public_url}{metadata_path}"'
        headers = {"WWW-Authenticate": f'{challenge}, scope="{scope}"'}
        return JSONResponse({"error": message}, status, headers)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get(metadata_path)
    def resource_metadata() -> Response:
        """Tells a client where to sign in (OAuth protected resource metadata, RFC 9728)."""
        if tokens is None:
            return Response(status_code=404)
        body = {"resource": f"{public_url}/mcp", "authorization_servers": [tokens.issuer]}
        body["scopes_supported"] = [scope]
        return JSONResponse(body)

    @app.post("/mcp")
    async def mcp(request: Request) -> Response:
        origin = request.headers.get("origin")
        if origin and origin not in allowed_origins:  # a web page is calling: DNS rebinding
            log.info("403: origin %.60r is not allowed", origin)
            return JSONResponse({"error": "This origin is not allowed."}, 403)
        if tokens:
            try:
                await run_in_threadpool(tokens.check, request.headers.get("authorization"))
            # The caller gets a fixed text. The exact reason is only in the log of this server.
            except TokenError as err:
                log.info("401: %s", err)
                return refuse(401, "Send a valid access token for this server.", "invalid_token")
            except ScopeError as err:
                log.info("403: %s", err)
                return refuse(403, "The token lacks the permission.", "insufficient_scope")
        raw = b""
        async for part in request.stream():
            raw += part
            if len(raw) > MAX_BODY:
                return JSONResponse({"error": "The message is too large."}, 413)
        body: object = None
        try:
            try:
                body = json.loads(raw)
            except (ValueError, RecursionError) as err:
                raise RpcError(400, -32700, "The body is not JSON.") from err
            if isinstance(body, dict) and not isinstance(body.get("id"), str | int | None):
                body = None  # an ID that we could not send back
            note(request.headers, body)
            if older_clients and is_older(request.headers, body):
                reply = await run_in_threadpool(handle_older, by_name, request.headers, body)
                return Response(status_code=202) if reply is None else JSONResponse(reply)
            method, params = check_request(request.headers, body)
            result = await run_in_threadpool(handle, by_name, method, params)
        except RpcError as err:
            message_id = body.get("id") if isinstance(body, dict) else None
            reply = {"jsonrpc": "2.0", "id": message_id, "error": err.body}
            return JSONResponse(reply, err.status)
        info = {"name": NAME, "version": __version__}
        done = {"resultType": "complete", "_meta": {f"{META}serverInfo": info}} | result
        return JSONResponse({"jsonrpc": "2.0", "id": body["id"], "result": done})

    return app
