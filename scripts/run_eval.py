"""Run the evaluation against a profile and save the result in eval/results/.

  python scripts/run_eval.py --profile stub     # no network
  python scripts/run_eval.py --profile local    # Ollama + Qdrant running (docker compose)
  python scripts/run_eval.py --profile free     # local model + AI Search Free
  python scripts/run_eval.py --profile payg     # after 'azd up'; uses your Entra ID sign-in
  python scripts/run_eval.py --profile env      # your own resources, from .env

Results are written to eval/results/<profile>-<date>.json. Commit them with your PR when
a challenge asks for eval evidence.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date

from _modes import MODES, ROOT, apply_mode


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--label", default="", help="Extra name for the result file")
    parser.add_argument("--ingest", action="store_true", help="Index data/docs before evaluating")
    args, rest = parser.parse_known_args()

    apply_mode(args.profile)

    from fernhollow.evaluation import main as evaluate

    suffix = f"-{args.label}" if args.label else ""
    out = ROOT / "eval" / "results" / f"{args.profile}-{date.today().isoformat()}{suffix}.json"
    extra = ["--ingest"] if args.ingest or args.profile == "local" else []
    code = evaluate(
        ["--golden", str(ROOT / "eval" / "golden.jsonl"), "--out", str(out), *extra, *rest]
    )
    if not any(option.startswith("--out") for option in rest):
        print(f"\nSaved in {out.relative_to(ROOT).as_posix()}")
    return code


if __name__ == "__main__":
    sys.exit(main())
