"""Reference solution for Task 14.2. Try the starter first."""

import re
from collections import Counter


def plan(source: dict[str, str], ledger: dict[str, str]) -> dict[str, list[str]]:
    both = source.keys() & ledger.keys()
    return {
        "new": sorted(source.keys() - ledger.keys()),
        "changed": sorted(name for name in both if source[name] != ledger[name]),
        "deleted": sorted(ledger.keys() - source.keys()),
    }


def redact(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[email]", text)
    return re.sub(r"\+\d(?:[ -]?\d){7,14}(?!\d)", "[phone]", text)


def biggest_share(records: list[dict], key: str) -> float:
    counts = Counter(record.get(key) for record in records)
    return max(counts.values()) / len(records) if records else 0.0


def expired(records: list[dict], now: int, keep_days: int) -> list[str]:
    limit = now - keep_days * 86_400
    return [r["id"] for r in records if r["created"] < limit and not r["legal_hold"]]
