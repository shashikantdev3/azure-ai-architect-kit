"""Reference answer for Task 01.3. Try model_choice_starter.py first.

Prices are USD per 1 million tokens, Global Standard, from the Azure Retail Prices API on
3 December 2026 (docs/research-notes.md). Check them again before you rely on them.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

PRICES = {
    "gpt-5.4-mini": {"input": 0.75, "cached_input": 0.075, "output": 4.50},
    "gpt-5.4-nano": {"input": 0.20, "cached_input": 0.02, "output": 1.25},
    # Local models cost nothing per token. You pay for the machine instead.
    "local": {"input": 0.0, "cached_input": 0.0, "output": 0.0},
}


def request_cost(
    prompt_tokens: int, completion_tokens: int, price: dict, cached_tokens: int = 0
) -> float:
    """Cost of one request in USD. Reasoning tokens are already inside completion_tokens
    and are billed as output. Cached tokens are part of prompt_tokens, billed cheaper."""
    uncached = prompt_tokens - cached_tokens
    total = (
        uncached * price["input"]
        + cached_tokens * price["cached_input"]
        + completion_tokens * price["output"]
    )
    return total / 1_000_000


def monthly_cost(
    users: int, questions_per_user_per_day: float, cost_per_question: float, days: int = 22
) -> float:
    """Token cost for a month of use (22 working days by default)."""
    return users * questions_per_user_per_day * days * cost_per_question


def peak_tokens_per_minute(
    users: int,
    questions_per_user_per_day: float,
    tokens_per_question: int,
    peak_hour_share: float = 0.2,
) -> int:
    """Tokens per minute in the busiest hour, the number you size quota (TPM) against.

    peak_hour_share is the share of a day's questions asked in the busiest hour.
    """
    questions_in_peak_hour = users * questions_per_user_per_day * peak_hour_share
    return math.ceil(questions_in_peak_hour * tokens_per_question / 60)


def choose_model(
    candidates: list[dict],
    min_hit_rate: float,
    min_keyword_coverage: float,
    max_p95_latency_ms: int,
) -> dict | None:
    """The cheapest candidate that meets every bar, or None if nothing passes.

    Each candidate is a dict with: name, hit_rate, keyword_coverage, p95_latency_ms,
    cost_per_question.
    """
    passing = [
        c
        for c in candidates
        if c["hit_rate"] >= min_hit_rate
        and c["keyword_coverage"] >= min_keyword_coverage
        and c["p95_latency_ms"] <= max_p95_latency_ms
    ]
    if not passing:
        return None
    return min(passing, key=lambda c: (c["cost_per_question"], c["p95_latency_ms"]))


def candidate_from_result(path: str | Path, price: dict) -> dict:
    """Turn an eval result file (eval/results/*.json) into a candidate."""
    report = json.loads(Path(path).read_text(encoding="utf-8"))
    s = report["summary"]
    return {
        "name": f"{report.get('model', '?')} ({Path(path).stem})",
        "hit_rate": s["hit_rate"],
        "keyword_coverage": s["keyword_coverage"],
        "p95_latency_ms": s.get("p95_latency_ms", 0),
        "cost_per_question": request_cost(
            round(s.get("avg_prompt_tokens", 0)), round(s.get("avg_completion_tokens", 0)), price
        ),
    }
