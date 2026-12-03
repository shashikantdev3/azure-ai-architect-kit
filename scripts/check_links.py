"""Fail on broken relative links in Markdown files (fast, offline).

External links are checked separately in CI with lychee, because websites go up and down.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SKIP_DIRS = {".git", ".venv", "node_modules", "site", ".azure"}


def markdown_files() -> list[Path]:
    return [p for p in ROOT.rglob("*.md") if not any(part in SKIP_DIRS for part in p.parts)]


def main() -> int:
    errors = []
    files = markdown_files()
    for path in files:
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part = target.split("#", 1)[0]
            if not file_part:
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                errors.append(f"{path.relative_to(ROOT).as_posix()}: broken link -> {target}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"Checked {len(files)} Markdown files, {len(errors)} broken relative links.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
