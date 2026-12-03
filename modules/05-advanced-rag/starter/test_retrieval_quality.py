"""Tests for Task 05.1.

  pytest modules/05-advanced-rag/starter -q                        # tests your starter
  STARTER_IMPL=solution pytest modules/05-advanced-rag/starter -q  # tests solution.py (CI)
"""

import importlib
import math
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "retrieval_quality_starter"
)


def item(**changes):
    base = {
        "category": "answerable",
        "hit": True,
        "refused": False,
        "keyword_coverage": 1.0,
        "cited": True,
        "reciprocal_rank": 1.0,
    }
    return {**base, **changes}


def test_precision_divides_by_k():
    assert impl.precision_at_k(["a", "x", "b", "y"], ["a", "b"], 4) == pytest.approx(0.5)
    assert impl.precision_at_k(["a"], ["a"], 4) == pytest.approx(0.25)
    with pytest.raises(ValueError):
        impl.precision_at_k(["a"], ["a"], 0)


def test_recall_counts_distinct_expected_docs():
    assert impl.recall_at_k(["a", "x"], ["a", "b"], 4) == pytest.approx(0.5)
    assert impl.recall_at_k(["x", "y", "a"], ["a"], 2) == 0.0
    assert impl.recall_at_k(["x"], [], 4) == 1.0


def test_ndcg_rewards_relevant_results_near_the_top():
    assert impl.ndcg_at_k(["a", "x"], ["a"], 4) == pytest.approx(1.0)
    assert impl.ndcg_at_k(["x", "a"], ["a"], 4) == pytest.approx(1 / math.log2(3))
    two = impl.ndcg_at_k(["a", "x", "b"], ["a", "b"], 4)
    assert two == pytest.approx((1 + 0.5) / (1 + 1 / math.log2(3)))
    assert impl.ndcg_at_k(["x", "y"], ["a"], 4) == 0.0
    assert impl.ndcg_at_k([], [], 4) == 1.0


def test_failure_buckets_in_order():
    assert impl.failure_bucket(item()) == "ok"
    assert impl.failure_bucket(item(hit=False, refused=True)) == "retrieval_miss"
    assert impl.failure_bucket(item(refused=True, keyword_coverage=0)) == "wrong_refusal"
    assert impl.failure_bucket(item(keyword_coverage=0.5, cited=False)) == "facts_missing"
    assert impl.failure_bucket(item(cited=False, reciprocal_rank=0.5)) == "not_cited"
    assert impl.failure_bucket(item(reciprocal_rank=0.5)) == "ranked_low"


def test_failure_buckets_out_of_scope():
    assert impl.failure_bucket(item(category="out_of_scope", hit=False, refused=True)) == "ok"
    out = item(category="out_of_scope", hit=False, refused=False)
    assert impl.failure_bucket(out) == "missed_refusal"


def test_regressions_quality_and_latency():
    before = {"questions": 27, "hit_rate": 0.95, "mrr": 0.90, "p95_latency_ms": 1000}
    after = {"questions": 30, "hit_rate": 0.94, "mrr": 0.80, "p95_latency_ms": 1500}
    assert impl.regressions(before, after) == [("mrr", 0.9, 0.8), ("p95_latency_ms", 1000, 1500)]


def test_regressions_ignore_small_changes_and_improvements():
    before = {"hit_rate": 0.90, "avg_latency_ms": 1000, "avg_prompt_tokens": 2000}
    after = {"hit_rate": 0.99, "avg_latency_ms": 1150, "avg_prompt_tokens": 1500}
    assert impl.regressions(before, after) == []
    assert impl.regressions(before, after, cost_tolerance=0.1) == [("avg_latency_ms", 1000, 1150)]
