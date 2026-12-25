"""Fail on broken links inside this repo (fast, offline).

Checks relative links, pictures, #headings, and links to this repo's own pages on github.com.
Links to other websites are checked separately in CI with lychee, because websites go up and down.
"""

from __future__ import annotations

import re
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OWN = re.compile(r"https://github\.com/shashikantdev3/azure-ai-architect-kit/(?:blob|tree)/main/")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CODE = re.compile(r"^ *```.*?^ *```", re.S | re.M)
SKIP_DIRS = {".git", ".venv", "node_modules", "site", ".azure"}


def markdown_files() -> list[Path]:
    return [p for p in ROOT.rglob("*.md") if not any(part in SKIP_DIRS for part in p.parts)]


@cache
def headings(path: Path) -> set[str]:
    """The #names that GitHub gives to the headings of a page."""
    names: set[str] = set()
    counts: dict[str, int] = {}
    text = CODE.sub("", path.read_text(encoding="utf-8"))
    for title in re.findall(r"^#{1,6} (.+?)\s*$", text, re.M):
        title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title)
        name = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        count = counts.get(name, 0)
        counts[name] = count + 1
        names.add(f"{name}-{count}" if count else name)
    return names


def problem(path: Path, target: str) -> str | None:
    base = path.parent
    if own := OWN.match(target):
        base, target = ROOT, target[own.end() :]
    elif re.match(r"[a-z]+:", target):
        return None  # another website, or mailto:
    file_part, _, heading = target.partition("#")
    page = (base / file_part).resolve() if file_part else path
    if not page.exists():
        return "file not found"
    if heading and page.suffix == ".md" and heading not in headings(page):
        return "heading not found"
    return None


def main() -> int:
    errors = []
    files = markdown_files()
    for path in files:
        text = CODE.sub("", path.read_text(encoding="utf-8"))
        for target in LINK.findall(text):
            if reason := problem(path, target):
                errors.append(f"{path.relative_to(ROOT).as_posix()}: {reason} -> {target}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"Checked {len(files)} Markdown files, {len(errors)} broken links inside the repo.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
