"""Reference answer for Task 05.1: retrieval metrics, failure buckets and run comparison.

Try retrieval_quality_starter.py first. All metrics work on document ids in ranked order,
as stored in eval/results/*.json (retrieved_docs) and eval/golden.jsonl (expected_docs).
"""

from __future__ import annotations

import math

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
    """Share of the top k results that are relevant. Divides by k, even if fewer came back."""
    if k <= 0:
        raise ValueError("k must be at least 1")
    return sum(1 for doc in retrieved[:k] if doc in expected) / k


def recall_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """Share of the expected documents found in the top k. 1.0 when nothing is expected."""
    if not expected:
        return 1.0
    return len(set(retrieved[:k]) & set(expected)) / len(set(expected))


def ndcg_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """Normalised discounted cumulative gain with yes/no relevance.

    DCG adds 1 / log2(position + 1) for each relevant result (position from 1).
    The ideal DCG puts min(len(expected), k) relevant results at the top. 1.0 when nothing is
    expected.
    """
    if not expected:
        return 1.0
    dcg = sum(
        1 / math.log2(position + 1)
        for position, doc in enumerate(retrieved[:k], start=1)
        if doc in expected
    )
    ideal = sum(1 / math.log2(position + 1) for position in range(1, min(len(expected), k) + 1))
    return dcg / ideal


def failure_bucket(item: dict) -> str:
    """Put one result item (from eval/results/*.json) into the first bucket that fits.

    Out of scope: ok if refused, otherwise missed_refusal.
    Answerable, in this order: retrieval_miss (no expected doc found), wrong_refusal
    (found but refused), facts_missing (keyword_coverage below 1), not_cited, ranked_low
    (reciprocal_rank below 1), otherwise ok.
    """
    if item.get("category") == "out_of_scope":
        return "ok" if item["refused"] else "missed_refusal"
    if not item["hit"]:
        return "retrieval_miss"
    if item["refused"]:
        return "wrong_refusal"
    if item["keyword_coverage"] < 1:
        return "facts_missing"
    if not item["cited"]:
        return "not_cited"
    if item["reciprocal_rank"] < 1:
        return "ranked_low"
    return "ok"


def regressions(
    before: dict[str, float],
    after: dict[str, float],
    tolerance: float = 0.02,
    cost_tolerance: float = 0.2,
) -> list[tuple[str, float, float]]:
    """Metrics that got worse by more than the allowed margin.

    Returns (metric, before, after) for metrics present in both summaries, in name order.
    Quality metrics: worse means after < before - tolerance (absolute, for example 2 points).
    Latency and tokens: worse means after > before x (1 + cost_tolerance) and after > before.
    Latency is noisy, so its margin is relative and wider.
    """
    worse = []
    for metric in sorted(set(before) & set(after)):
        if metric == "questions":
            continue
        old, new = float(before[metric]), float(after[metric])
        if metric in LOWER_IS_BETTER:
            if new > old * (1 + cost_tolerance) and new > old:
                worse.append((metric, old, new))
        elif new < old - tolerance:
            worse.append((metric, old, new))
    return worse
