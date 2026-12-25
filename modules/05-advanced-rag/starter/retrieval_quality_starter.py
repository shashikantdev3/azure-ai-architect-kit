"""Task 05.1: retrieval metrics, failure buckets and run comparison.

Fill in the functions marked TODO, then run:

  pytest modules/05-advanced-rag/starter -x

The reference answer is in solution.py. Try first.
"""

from __future__ import annotations

import math  # noqa: F401  (you will need it for ndcg_at_k)

# Metrics where a lower value is better. Every other summary metric: higher is better.
LOWER_IS_BETTER = {"avg_prompt_tokens", "avg_completion_tokens", "avg_latency_ms", "p95_latency_ms"}
BUCKETS = (
    "ok",
    "retrieval_miss",
    "wrong_refusal",
    "facts_missing",
    "not_cited",
    "ranked_low",
    "missed_refusal",
)


def precision_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """TODO: share of the top k results that are in expected. Divide by k, even if fewer
    results came back. Raise ValueError when k < 1.

    Example: found a, x, b, y; right are a and b; k = 4. Two of four are right: 0.5
    """
    raise NotImplementedError


def recall_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """TODO: share of the distinct expected documents found in the top k.
    Return 1.0 when expected is empty.

    Example: found a, x, b, y; right are a and b; k = 4. Both were found: 1.0
    """
    raise NotImplementedError


def failure_bucket(item: dict) -> str:
    """TODO: return the first group from BUCKETS that fits one result item.

    Out of scope (item["category"] == "out_of_scope"): "ok" if refused, else "missed_refusal".
    Answerable, in this order:
      not hit -> "retrieval_miss"; refused -> "wrong_refusal";
      keyword_coverage < 1 -> "facts_missing"; not cited -> "not_cited";
      reciprocal_rank < 1 -> "ranked_low"; otherwise "ok".
    """
    raise NotImplementedError


def regressions(
    before: dict[str, float],
    after: dict[str, float],
    tolerance: float = 0.02,
    cost_tolerance: float = 0.2,
) -> list[tuple[str, float, float]]:
    """TODO: (metric, before, after) for every metric in both summaries that got worse.

    Example: before {"hit_rate": 0.9}, after {"hit_rate": 0.8} gives [("hit_rate", 0.9, 0.8)]

    Skip "questions". Sort by metric name.
    Metrics in LOWER_IS_BETTER are worse when after > before * (1 + cost_tolerance)
    and after > before. Every other metric is worse when after < before - tolerance.
    """
    raise NotImplementedError


# ---- You can stop here. The rest is extra. ----


def ndcg_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """TODO: nDCG says how near the top the right results are.

    DCG   = sum of 1 / log2(position + 1) for each right result in the top k (position from 1)
    IDCG  = the best possible DCG: the first min(len(expected), k) positions are all right
    nDCG  = DCG / IDCG, and 1.0 when expected is empty.

    Example: found x, a; only a is right. It is in position 2, so DCG = 1 / log2(3) = 0.63.
    The best is position 1, so IDCG = 1 / log2(2) = 1. nDCG = 0.63. In Python: math.log2(3)
    """
    raise NotImplementedError
