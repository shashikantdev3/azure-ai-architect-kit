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
    """Cost of one request in USD.

    TODO: prompt_tokens is what you send, completion_tokens is what comes back. Prices are for
    1,000,000 tokens. cached_tokens are a part of prompt_tokens, and they cost only
    price["cached_input"].

    Example, gpt-5.4-mini, 2,000 tokens sent, 200 back, nothing cached:
        (2,000 x 0.75 + 200 x 4.50) / 1,000,000 = 0.0024
    """
    raise NotImplementedError


def monthly_cost(
    users: int, questions_per_user_per_day: float, cost_per_question: float, days: int = 22
) -> float:
    """TODO: token cost for a month of use."""
    raise NotImplementedError


def peak_tokens_per_minute(
    users: int,
    questions_per_user_per_day: float,
    tokens_per_question: int,
    peak_hour_share: float = 0.2,
) -> int:
    """TODO: tokens per minute in the busiest hour (round up).

    peak_hour_share is the share of a day's questions asked in the busiest hour.
    Example: 60 users, 10 questions, 100 tokens, share 0.5: 300 questions in that hour,
    so 30,000 tokens in 60 minutes: 500.
    """
    raise NotImplementedError


def choose_model(
    candidates: list[dict],
    min_hit_rate: float,
    min_keyword_coverage: float,
    max_p95_latency_ms: int,
) -> dict | None:
    """TODO: return the cheapest candidate that meets every bar, or None.

    Each candidate has: name, hit_rate, keyword_coverage, p95_latency_ms, cost_per_question.
    If two cost the same, prefer the faster one. min() can compare by two values, first the cost:
        min(good_ones, key=lambda c: (c["cost_per_question"], c["p95_latency_ms"]))
    """
    raise NotImplementedError


def candidate_from_result(path: str | Path, price: dict) -> dict:
    """Turn an eval result file (eval/results/*.json) into a candidate. Already done."""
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
