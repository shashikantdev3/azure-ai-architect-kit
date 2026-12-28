"""A small MCP client, and an adapter that gives the tools of an MCP server to our agent."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from itertools import count

import httpx
from pydantic import ConfigDict

from . import __version__
from .agent import Tool, ToolArgs, ToolProblem
from .mcp_server import META, VERSION


class McpError(RuntimeError):
    """The server could not be reached, or it refused the message."""


class McpClient:
    def __init__(
        self,
        url: str,
        http: httpx.Client | None = None,
        token: Callable[[], str] | None = None,
    ) -> None:
        self.url = url
        self._http = http or httpx.Client(timeout=30)
        self._token = token
        self._ids = count(1)

    def request(self, method: str, **params) -> dict:
        info = {"name": "fernhollow-agent", "version": __version__}
        meta = {
            f"{META}protocolVersion": VERSION,
            f"{META}clientInfo": info,
            f"{META}clientCapabilities": {},
        }
        headers = {
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": VERSION,
            "Mcp-Method": method,
        }
        if method == "tools/call":
            headers["Mcp-Name"] = params["name"]
        if self._token:
            headers["Authorization"] = f"Bearer {self._token()}"
        message = {"jsonrpc": "2.0", "id": next(self._ids), "method": method}
        try:
            response = self._http.post(
                self.url, json=message | {"params": params | {"_meta": meta}}, headers=headers
            )
            reply = response.json()
        except (httpx.HTTPError, ValueError) as err:
            raise McpError(f"No usable answer from {self.url}: {type(err).__name__}") from err
        if "error" in reply or "result" not in reply:
            error = reply.get("error")
            detail = error.get("message") if isinstance(error, dict) else error
            raise McpError(f"HTTP {response.status_code}: {detail}")
        return reply["result"]

    def list_tools(self) -> list[dict]:
        return self.request("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict) -> object:
        """Return the data. Raises ToolProblem when the tool ran but could not help."""
        result = self.request("tools/call", name=name, arguments=arguments)
        text = "\n".join(p.get("text", "") for p in result.get("content", []))
        if result.get("isError"):
            raise ToolProblem(text)
        data = result.get("structuredContent", text)
        return data["result"] if isinstance(data, dict) and set(data) == {"result"} else data


class AnyArgs(ToolArgs):
    """The server checks the arguments against its own schema."""

    model_config = ConfigDict(extra="allow")


@dataclass(frozen=True)
class RemoteTool(Tool):
    schema: dict = field(default_factory=dict)

    def spec(self) -> dict:
        function = {"name": self.name, "description": self.description, "parameters": self.schema}
        return {"type": "function", "function": function}


def remote_tools(client: McpClient, allowed_reads: set[str]) -> list[Tool]:
    """Take only the tools that *you* listed.

    The server also says which tools are read-only (`readOnlyHint`). That is a claim by somebody
    else, so it does not decide anything here.
    """

    def caller(name: str) -> Callable[..., object]:
        return lambda **arguments: client.call_tool(name, arguments)

    return [
        RemoteTool(
            name=tool["name"],
            description=tool.get("description", "")[:1024],
            args=AnyArgs,
            run=caller(tool["name"]),
            schema=tool["inputSchema"],
        )
        for tool in client.list_tools()
        if tool["name"] in allowed_reads
    ]
