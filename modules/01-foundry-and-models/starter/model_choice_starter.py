"""Task 01.3: turn tokens into money, and eval results into a model choice.

Fill in the four functions marked TODO, then run:

  pytest modules/01-foundry-and-models/starter -x

The reference answer is in solution.py. Try first.
"""

from __future__ import annotations

import json
import math  # noqa: F401  (for peak_tokens_per_minute)
from pathlib import Path

# USD per 1 million tokens, Global Standard (the usual way to run a model), Azure Retail Prices API, 3 December 2026.
PRICES = {
    "gpt-5.4-mini": {"input": 0.75, "cached_input": 0.075, "output": 4.50},
    "gpt-5.4-nano": {"input": 0.20, "cached_input": 0.02, "output": 1.25},
    "local": {"input": 0.0, "cached_input": 0.0, "output": 0.0},
}


def request_cost(
    prompt_tokens: int, completion_tokens: int, price: dict, cached_tokens: int = 0
) -> float:
    """Cost of one request in USD."""

    uncached_tokens = prompt_tokens - cached_tokens

    total_cost = (
        uncached_tokens * price["input"]
        + cached_tokens * price["cached_input"]
        + completion_tokens * price["output"]
    ) / 1_000_000

    return total_cost


def monthly_cost(
    users: int, questions_per_user_per_day: float, cost_per_question: float, days: int = 22
) -> float:
  MCost = users*questions_per_user_per_day*cost_per_question*days
  return MCost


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

