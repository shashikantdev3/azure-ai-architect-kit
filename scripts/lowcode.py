r"""Prepare our services for a low-code agent such as Copilot Studio.

Check an MCP server the way an older client would use it:
  python scripts/lowcode.py check http://127.0.0.1:8001/mcp
  python scripts/lowcode.py check http://127.0.0.1:8001/mcp --call get_turbine turbine_id=T-07

Keep the tool list that is in use, then compare a new list with it:
  python scripts/lowcode.py check http://127.0.0.1:8001/mcp --save tools.json
  python scripts/lowcode.py check new-tools.json --contract tools.json

Write the file that a custom connector imports:
  python scripts/lowcode.py connector api --host my-app.example.com --out api-connector.json
  python scripts/lowcode.py connector mcp --host my-server.example.com --tenant <tenant-id> \
      --server-app <client-id> --out mcp-connector.json

It only talks to the address that you give it. See modules/16-bridge-to-low-code.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import _modes  # noqa: F401  (puts src and src/api on the path)
from fernhollow.lowcode import (
    GOOD_TOOLS,
    MAX_BYTES,
    MAX_SECONDS,
    MAX_TOOLS,
    NO_WORDS,
    REPORTED_VERSION,
    OlderClient,
    api_connector,
    contract_changes,
    mcp_connector,
    tool_problems,
)
from fernhollow.mcp_client import McpError


def show(label: str, problems: list[str], good: str) -> int:
    print(f"{'FIX ' if problems else 'OK  '} {label}: {'' if problems else good}".rstrip())
    for problem in problems:
        print(f"       - {problem}")
    return len(problems)


def check(args: argparse.Namespace) -> int:
    client, bad = None, 0
    if args.target.startswith(("http://", "https://")):
        client = OlderClient(args.target)
        try:
            hello = client.open()
            tools = client.list_tools()
        except McpError as err:
            print(f"STOP Opening like an older client: {err}")
            if "HTTP 401" in str(err):
                print("     It asks for a sign-in. That is right for an address on the internet.")
            return 1
        agreed = hello.get("protocolVersion")
        print(
            f"OK   Opening like an older client: asked for {REPORTED_VERSION}, agreed on {agreed}"
        )
    else:
        tools = read_tools(args.target)
    number = (
        [] if 0 < len(tools) <= MAX_TOOLS else [f"{len(tools)} tools, allowed: 1 to {MAX_TOOLS}"]
    )
    bad += show("Number of tools", number, f"{len(tools)} (best results with up to {GOOD_TOOLS})")
    for tool in tools:
        bad += show(f"Tool {tool['name']}", tool_problems(tool), "no known problem")
    if args.save:
        Path(args.save).write_text(json.dumps(tools, indent=2) + "\n", "utf-8", newline="\n")
        print(f"Saved the tool list in {args.save}.")
    if args.contract:
        breaks, test_again = contract_changes(read_tools(args.contract), tools)
        bad += show("Compared with the list in use", breaks, "nothing breaks")
        for note in test_again:
            print(f"TEST {note}")
    if args.call and client:
        bad += show(*try_call(client, args.call[0], args.call[1:]))
    print("Ready." if not bad else f"{bad} to fix.")
    return 1 if bad else 0


def read_tools(name: str) -> list[dict]:
    try:
        data = json.loads(Path(name).read_text(encoding="utf-8-sig"))
    except OSError:
        sys.exit(f"STOP Cannot read {name}. Is the path right? An address begins with http://")
    except ValueError as err:
        sys.exit(f"STOP {name} is not valid JSON: {err}")
    tools = data.get("tools") if isinstance(data, dict) else data
    if not isinstance(tools, list) or not all(isinstance(t, dict) and "name" in t for t in tools):
        sys.exit(f"STOP {name} is not a list of tools, each with a name.")
    return tools


def try_call(client: OlderClient, name: str, pairs: list[str]) -> tuple[str, list[str], str]:
    arguments = dict(pair.split("=", 1) for pair in pairs)
    start = time.perf_counter()
    try:
        result = client.call_tool(name, arguments)
    except McpError as err:
        return f"Call {name}", [str(err)], ""
    seconds = time.perf_counter() - start
    size = len(json.dumps(result, ensure_ascii=False).encode())
    problems = []
    if result.get("isError"):
        problems.append(" ".join(part.get("text", "") for part in result.get("content", [])))
    if size > MAX_BYTES:
        problems.append(f"{size:,} bytes, the limit is {MAX_BYTES:,}")
    if seconds > MAX_SECONDS:
        problems.append(f"{seconds:.0f} seconds, the limit is {MAX_SECONDS}")
    good = f"{size:,} of {MAX_BYTES:,} bytes, {seconds:.1f} of {MAX_SECONDS} seconds"
    return f"Call {name}", problems, good


def connector(args: argparse.Namespace) -> int:
    sign_in = (args.tenant, args.server_app, args.permission) if args.tenant else None
    if args.kind == "mcp":
        result = mcp_connector(args.host, sign_in)
    else:
        from app.main import create_app

        result = api_connector(create_app().openapi(), args.host, sign_in)
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, "utf-8", newline="\n")
        print(f"Wrote {args.out}. It holds no secret.")
    else:
        print(text, end="")
    if not sign_in:
        print("Careful: this file asks for no sign-in.", file=sys.stderr)
    if NO_WORDS in text:
        print(f"Careful: replace every '{NO_WORDS}' before you import it.", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("check", help="Would an older, low-code client get along with it?")
    one.add_argument("target", help="Address of an MCP server, or a JSON file with a tool list")
    one.add_argument("--contract", help="JSON file with the tool list that is in use today")
    one.add_argument("--save", help="Write the tool list to this file")
    one.add_argument("--call", nargs="+", metavar=("TOOL", "NAME=VALUE"), help="Call one tool")
    two = commands.add_parser("connector", help="Write the file for a custom connector")
    two.add_argument("kind", choices=("api", "mcp"))
    two.add_argument("--host", required=True, help="Host name only, without https://")
    two.add_argument("--tenant")
    two.add_argument("--server-app", help="Client ID of the service that is called")
    two.add_argument("--permission", default="read")
    two.add_argument("--out")
    args = parser.parse_args()
    if args.command == "check":
        if args.call and not all("=" in pair for pair in args.call[1:]):
            parser.error("Write the inputs of --call as NAME=VALUE.")
        if args.call and not args.target.startswith(("http://", "https://")):
            parser.error("--call needs the address of a server, not a file.")
        return check(args)
    if not re.fullmatch(r"[A-Za-z0-9.-]+(:\d+)?", args.host):
        parser.error("--host is the host name only, for example my-app.example.com")
    if args.server_app and not re.fullmatch(r"[A-Za-z0-9-]+", args.server_app):
        parser.error("--server-app is the client ID only, without api://")
    if bool(args.tenant) != bool(args.server_app):
        parser.error("Use --tenant and --server-app together.")
    return connector(args)


if __name__ == "__main__":
    sys.exit(main())
