"""Record a release, then ask whether the current state may replace it.

  python scripts/release.py record v1        # writes .releases/v1.json
  python scripts/release.py compare v1       # what changed, what to test, is it worse?

`compare` ends with exit code 1 when a quality number fell by more than --tolerance, so a
pipeline can stop there. The default profile is stub: no network. See modules/13-llmops.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime

from _modes import MODES, ROOT, apply_mode, load_documents

STORE = ROOT / ".releases"


def current() -> dict:
    from fernhollow.config import Settings
    from fernhollow.evaluation import run
    from fernhollow.factory import build_service
    from fernhollow.release import commit, describe

    settings = Settings.from_env()
    rag = build_service(settings)
    load_documents(settings, rag)
    quality, _ = run(str(ROOT / "eval" / "golden.jsonl"), rag)
    return {
        "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": commit(),
        "parts": describe(settings),
        "quality": quality,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("action", choices=("record", "compare"))
    parser.add_argument("name")
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--tolerance", type=float, default=0.02)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[\w.-]+", args.name):
        parser.error("use letters, digits, '.', '-' and '_' in the name")
    file = STORE / f"{args.name}.json"
    if args.action == "compare" and not file.is_file():
        parser.error(f"no release '{args.name}'; record it first")

    apply_mode(args.profile)
    now = current()
    if args.action == "record":
        STORE.mkdir(exist_ok=True)
        file.write_text(json.dumps(now, indent=2), encoding="utf-8")
        for part, value in now["parts"].items():
            print(f"  {part:<11} {value}")
        print(f"Recorded as {file.relative_to(ROOT).as_posix()}, commit {now['commit']}")
        return 0

    from fernhollow.release import changed, checks_for, worse

    before = json.loads(file.read_text(encoding="utf-8"))
    parts = changed(before["parts"], now["parts"])
    for part in parts:
        print(f"  {part:<11} {before['parts'].get(part)}  ->  {now['parts'][part]}")
    print("Changed:", ", ".join(parts) or "nothing")
    print("Test:   ", "; ".join(checks_for(parts)) or "nothing new to test")
    reasons = worse(before["quality"], now["quality"], args.tolerance)
    for reason in reasons:
        print("WORSE:  ", reason)
    if args.profile == "stub" and {"prompt", "model"} & set(parts):
        print("NOTE:    the stub cannot judge a new prompt or model: it reads neither.")
        print("         Record and compare both versions with --profile local or payg.")
    print("Decision:", "STOP" if reasons else "the evaluation does not stop this release")
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
