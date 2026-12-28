"""A stand-in for Fernhollow's maintenance system: turbines and parts from data/fleet.

In a real solution these two functions would call an API. Everything above them (the tools,
the agent, the MCP server) would stay the same.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from .models import tokenize

FLEET_DIR = Path(__file__).resolve().parents[2] / "data" / "fleet"


class NotFound(LookupError):
    """The caller asked for something that does not exist. The message is safe to show."""


@cache
def _load(name: str) -> tuple[dict, ...]:
    return tuple(json.loads((FLEET_DIR / name).read_text(encoding="utf-8")))


def get_turbine(turbine_id: str) -> dict:
    for turbine in _load("turbines.json"):
        if turbine["id"] == turbine_id.strip().upper():
            return dict(turbine)
    known = ", ".join(t["id"] for t in _load("turbines.json"))
    raise NotFound(f"No turbine '{turbine_id}'. Known turbines: {known}")


def find_parts(query: str) -> list[dict]:
    """Match a part number exactly, or the words of a part name."""
    wanted = query.strip().upper()
    parts = _load("parts.json")
    exact = [dict(p) for p in parts if p["number"] == wanted]
    if exact:
        return exact
    words = {w.rstrip("s") for w in tokenize(query)}
    scored = [
        (len(words & {w.rstrip("s") for w in tokenize(part["name"])}), dict(part)) for part in parts
    ]
    best = max((score for score, _ in scored), default=0)
    if not best:
        raise NotFound(f"No part matches '{query}'. Search by part number or by name.")
    return [part for score, part in scored if score == best]
