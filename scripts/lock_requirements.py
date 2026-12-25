"""Write the Python lock files again after you change a requirements*.in file. Needs uv.

  python scripts/lock_requirements.py              # keep current versions where possible
  python scripts/lock_requirements.py --upgrade    # move to the newest allowed versions

Releases younger than the cooldown (7 days) are ignored. Only packages with a ready-made wheel
are allowed, so installing never runs a package's own build script. See docs/supply-chain.md.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta

from check_pins import LOCKS, ROOT


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upgrade", action="store_true")
    parser.add_argument("--cooldown-days", type=int, default=7)
    args = parser.parse_args()
    if not shutil.which("uv"):
        print("uv is not installed. See https://docs.astral.sh/uv/getting-started/installation/")
        return 1
    newest = (datetime.now(UTC) - timedelta(days=args.cooldown_days)).date().isoformat()
    options = ["--generate-hashes", "--universal", "--python-version", "3.12", "--no-build"]
    options += ["--exclude-newer", newest, "--quiet"]
    if args.upgrade:
        options.append("--upgrade")
    for name in LOCKS:
        print(f"Locking {name}.txt (releases before {newest})")
        command = ["uv", "pip", "compile", f"{name}.in", "-o", f"{name}.txt", *options]
        if subprocess.run(command, cwd=ROOT, check=False).returncode:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
