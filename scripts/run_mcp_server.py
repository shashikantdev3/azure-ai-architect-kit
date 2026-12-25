"""Offer the technician tools over MCP on your own computer.

  python scripts/run_mcp_server.py                     # http://127.0.0.1:8001/mcp, no sign-in
  python scripts/run_agent.py --mcp http://127.0.0.1:8001/mcp "Why is T-07 stopped?"

With Entra ID tokens (needed before anybody else may reach it):
  python scripts/run_mcp_server.py --tenant <tenant-id> --audience <app-id> --permission read

With clients that still speak the older protocol, for example some low-code products:
  python scripts/run_mcp_server.py --older-clients

See modules/08-mcp-and-a2a and modules/16-bridge-to-low-code.
"""

from __future__ import annotations

import argparse
import logging
import sys

from _modes import MODES, apply_mode, load_documents


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8001)
    parser.add_argument("--tenant")
    parser.add_argument("--audience", help="Client ID of this server's app registration")
    parser.add_argument("--permission", default="read")
    parser.add_argument("--older-clients", action="store_true", help="Also answer `initialize`")
    parser.add_argument("--public-url", help="The address that callers use, if it is another one")
    args = parser.parse_args()
    if bool(args.tenant) != bool(args.audience):
        parser.error("Use --tenant and --audience together.")
    if args.host not in ("127.0.0.1", "localhost") and not args.tenant:
        parser.error("Without --tenant and --audience this server only listens on 127.0.0.1.")

    apply_mode(args.profile)

    import uvicorn

    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.mcp_server import create_mcp_app
    from fernhollow.technician import technician_tools
    from fernhollow.tokens import EntraTokenChecker

    settings = Settings.from_env()
    rag = build_service(settings)
    load_documents(settings, rag)
    tokens = None
    if args.tenant:
        tokens = EntraTokenChecker(args.tenant, args.audience, args.permission)
    app = create_mcp_app(
        technician_tools(rag),
        tokens=tokens,
        public_url=(args.public_url or f"http://{args.host}:{args.port}").rstrip("/"),
        older_clients=args.older_clients,
    )
    log = logging.getLogger("fernhollow.mcp")
    log.setLevel(logging.INFO)
    lines = logging.StreamHandler()
    lines.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%H:%M:%S"))
    log.addHandler(lines)
    print(f"MCP server on http://{args.host}:{args.port}/mcp (Ctrl+C to stop)")
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
