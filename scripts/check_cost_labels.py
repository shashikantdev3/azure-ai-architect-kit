"""Fail if any module task or challenge has no valid cost label.

Rules (see modules/_template/README.md):
- Every task heading  `### Task NN.N: ...`  needs a `**Cost:**` line and a `**Time:**` line.
- Every challenge heading  `### CNN.N: ...`  needs `**Cost:**`, `**Difficulty:**`,
  `**Level:**` and `**Done when:**` lines. Levels are explained in docs/role-levels.md.
- A cost is one or more labels from COST_LABELS joined with " + ".
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COST_LABELS = {"Local", "Free tier", "Pay-as-you-go", "Secure", "Needs licence", "Needs admin"}
DIFFICULTIES = {"Starter", "Intermediate", "Advanced"}
LEVELS = {"Architect", "Senior", "Principal"}

TASK = re.compile(r"^### Task \d{2}\.\d+:", re.M)
CHALLENGE = re.compile(r"^### C\d{2}\.\d+:", re.M)
COST = re.compile(r"\*\*Cost:\*\*\s*([^|\n]+)")
DIFFICULTY = re.compile(r"\*\*Difficulty:\*\*\s*([A-Za-z]+)")
LEVEL = re.compile(r"\*\*Level:\*\*\s*([A-Za-z]+)")


def sections(text: str, pattern: re.Pattern[str]) -> list[tuple[str, str]]:
    starts = [m.start() for m in pattern.finditer(text)]
    out = []
    for start in starts:
        end = text.find("\n## ", start)
        nxt = text.find("\n### ", start + 4)
        stops = [s for s in (end, nxt, len(text)) if s != -1]
        body = text[start : min(stops)]
        out.append((body.splitlines()[0], body))
    return out


def check_cost(heading: str, body: str, errors: list[str], where: str) -> None:
    match = COST.search(body)
    if not match:
        errors.append(f"{where}: '{heading}' has no **Cost:** line")
        return
    labels = [part.strip() for part in match.group(1).split("+")]
    bad = [label for label in labels if label not in COST_LABELS]
    if bad:
        errors.append(f"{where}: '{heading}' has unknown cost label(s) {bad}")


def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    where = path.relative_to(ROOT).as_posix()
    for heading, body in sections(text, TASK):
        check_cost(heading, body, errors, where)
        if "**Time:**" not in body:
            errors.append(f"{where}: '{heading}' has no **Time:** estimate")
    for heading, body in sections(text, CHALLENGE):
        check_cost(heading, body, errors, where)
        difficulty = DIFFICULTY.search(body)
        if not difficulty or difficulty.group(1) not in DIFFICULTIES:
            errors.append(
                f"{where}: '{heading}' needs **Difficulty:** one of {sorted(DIFFICULTIES)}"
            )
        level = LEVEL.search(body)
        if not level or level.group(1) not in LEVELS:
            errors.append(f"{where}: '{heading}' needs **Level:** one of {sorted(LEVELS)}")
        if "**Done when:**" not in body:
            errors.append(f"{where}: '{heading}' has no **Done when:** line")
    return errors


def main() -> int:
    files = sorted((ROOT / "modules").glob("[0-9][0-9]-*/*.md"))
    errors = [e for f in files for e in check_file(f)]
    tasks = sum(len(TASK.findall(f.read_text(encoding="utf-8"))) for f in files)
    challenges = sum(len(CHALLENGE.findall(f.read_text(encoding="utf-8"))) for f in files)
    for error in errors:
        print(f"ERROR {error}")
    print(
        f"Checked {len(files)} files: {tasks} tasks, {challenges} challenges, {len(errors)} errors."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
