"""Run the API on your machine.

  python scripts/run_local.py --mode stub    # no model, no Azure: fake model, in-memory index
  python scripts/run_local.py --mode local   # Ollama + Qdrant (start them with docker compose)
  python scripts/run_local.py --mode free    # local model + Azure AI Search Free ('azd provision')
  python scripts/run_local.py --mode payg    # Azure models + Azure AI Search ('azd up')
  python scripts/run_local.py --mode env     # whatever your .env says (bring your own resources)

Values in your shell or .env always win over the mode defaults. Then open http://localhost:8000
"""

from __future__ import annotations

import argparse
import sys

from _modes import MODES, apply_mode


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--mode", choices=MODES, default="stub")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    loaded = apply_mode(args.mode)
    if loaded:
        print(f"Loaded from .env: {', '.join(sorted(loaded))}")

    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
