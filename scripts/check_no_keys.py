"""Fail if code or config uses key-based auth or contains something that looks like a secret.

This kit is "managed identity only". This check is a simple guard; CI also runs gitleaks.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN = ("src", "infra", "labs", "scripts", "eval", "docker-compose.yml", "azure.yaml")
SUFFIXES = {".py", ".bicep", ".json", ".yml", ".yaml", ".js", ".env", ".toml", ".cs", ".csproj"}
RULES = [
    (re.compile(r"api[-_]?key\s*[:=]\s*['\"][^'\"]{8,}", re.I), "hard-coded API key"),
    (re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}"), "storage account key"),
    (re.compile(r"\"api-key\"\s*:"), "api-key header (use Entra ID tokens)"),
    (re.compile(r"listKeys\(\)\.key1|listAdminKeys"), "service key read in Bicep"),
    (re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"disableLocalAuth:\s*false"), "local (key) auth turned on"),
]
ALLOW_MARKER = "check-no-keys: allow"


def files() -> list[Path]:
    out: list[Path] = []
    for item in SCAN:
        path = ROOT / item
        if path.is_file():
            out.append(path)
        elif path.is_dir():
            out += [p for p in path.rglob("*") if p.is_file() and p.suffix in SUFFIXES]
    return [p for p in out if p.name != "check_no_keys.py"]


def main() -> int:
    errors = []
    for path in files():
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if ALLOW_MARKER in line:
                continue
            for rule, label in RULES:
                if rule.search(line):
                    errors.append(f"{path.relative_to(ROOT).as_posix()}:{number}: {label}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"No-keys check: {len(errors)} problems.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
