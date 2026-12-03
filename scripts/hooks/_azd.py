"""Small helpers shared by the azd hooks. Standard library only."""

from __future__ import annotations

import json
import os
import subprocess


def env_values() -> dict[str, str]:
    """Current azd environment values (azd also exports most of them to hooks)."""
    values = dict(os.environ)
    try:
        out = subprocess.run(
            ["azd", "env", "get-values", "--output", "json"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        values.update(json.loads(out))
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        pass
    return values


def profile(values: dict[str, str]) -> str:
    return (values.get("DEPLOYMENT_PROFILE") or "payg").strip().lower()


def banner(title: str) -> None:
    line = "=" * 72
    print(f"\n{line}\n  {title}\n{line}")
