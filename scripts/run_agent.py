"""Ask the technician agent one question and see every step it takes.

  python scripts/run_agent.py "Why is T-07 stopped, and do we have a yaw motor?"
  python scripts/run_agent.py --profile local "..."   # Ollama (docker compose up -d)
  python scripts/run_agent.py --profile payg "..."    # after 'azd up'; uses your Entra ID sign-in
  python scripts/run_agent.py --mcp http://127.0.0.1:8001/mcp "..."   # tools from an MCP server

The stub profile follows fixed rules and needs no network. See modules/06-tools-and-agents.
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from _modes import MODES, apply_mode, load_documents

# With --mcp, only these tools are used, whatever else the server offers.
ALLOWED_REMOTE_TOOLS = {"get_turbine", "find_parts", "search_manuals"}


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("question")
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--max-steps", type=int, default=6)
    parser.add_argument("--mcp", metavar="URL", help="Take the tools from this MCP server")
    parser.add_argument("--json", action="store_true", help="Print the whole run as JSON")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    apply_mode(args.profile)

    from fernhollow.agent import run_agent
    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.technician import INSTRUCTIONS, build_tool_model, technician_tools

    settings = Settings.from_env()
    if args.mcp:
        from fernhollow.mcp_client import McpClient, McpError, remote_tools

        try:
            tools = remote_tools(McpClient(args.mcp), ALLOWED_REMOTE_TOOLS)
        except McpError as err:
            print(f"The agent cannot reach its tools. {err}")
            return 1
    else:
        rag = build_service(settings)
        load_documents(settings, rag)
        tools = technician_tools(rag)
    start = time.perf_counter()
    run = run_agent(
        build_tool_model(settings),
        tools,
        args.question,
        system=INSTRUCTIONS,
        max_steps=args.max_steps,
    )
    seconds = time.perf_counter() - start
    if args.json:
        print(json.dumps(run.to_dict(), indent=2, ensure_ascii=False))
        return 0
    for number, step in enumerate(run.steps, start=1):
        print(f"Step {number}: {step.tool}({json.dumps(step.arguments, ensure_ascii=False)})")
        result = json.dumps(step.result, ensure_ascii=False)
        print(f"        {result[:160]}{' ...' if len(result) > 160 else ''}")
    print(f"\n{run.answer}\n")
    print(
        f"[{run.status}; {run.model_calls} model calls; {len(run.steps)} tool calls; "
        f"{seconds:.1f} s; {run.usage}]"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
