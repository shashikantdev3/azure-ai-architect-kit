"""Tests for Task 01.3.

  pytest modules/01-foundry-and-models/starter -q                        # your starter
  STARTER_IMPL=solution pytest modules/01-foundry-and-models/starter -q  # solution.py (CI)
"""

import importlib
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "model_choice_starter"
)

MINI = {"input": 0.75, "cached_input": 0.075, "output": 4.50}


def test_request_cost_per_million():
    # 2,000 prompt tokens and 200 output tokens on gpt-5.4-mini.
    assert impl.request_cost(2000, 200, MINI) == pytest.approx(0.0024)


def test_cached_tokens_are_cheaper():
    full = impl.request_cost(2000, 200, MINI)
    cached = impl.request_cost(2000, 200, MINI, cached_tokens=1000)
    assert cached == pytest.approx(full - 1000 * (0.75 - 0.075) / 1_000_000)


def test_monthly_cost():
    # 2,000 users x 10 questions x 22 days x 0.0024 USD
    assert impl.monthly_cost(2000, 10, 0.0024) == pytest.approx(1056.0)


def test_peak_tokens_per_minute_rounds_up():
    # 2,000 x 10 x 0.2 = 4,000 questions in the peak hour, x 2,200 tokens / 60 minutes
    assert impl.peak_tokens_per_minute(2000, 10, 2200) == 146667


CANDIDATES = [
    {"name": "big", "hit_rate": 0.96, "keyword_coverage": 0.9, "p95_latency_ms": 4000,
     "cost_per_question": 0.0024},
    {"name": "small", "hit_rate": 0.96, "keyword_coverage": 0.85, "p95_latency_ms": 2500,
     "cost_per_question": 0.0006},
    {"name": "tiny", "hit_rate": 0.80, "keyword_coverage": 0.6, "p95_latency_ms": 900,
     "cost_per_question": 0.0},
]


def test_choose_cheapest_model_that_passes():
    assert impl.choose_model(CANDIDATES, 0.9, 0.8, 5000)["name"] == "small"


def test_raising_the_quality_bar_changes_the_choice():
    assert impl.choose_model(CANDIDATES, 0.9, 0.88, 5000)["name"] == "big"


def test_nothing_passes():
    assert impl.choose_model(CANDIDATES, 0.99, 0.8, 5000) is None


def test_equal_cost_prefers_faster():
    twins = [
        {**CANDIDATES[1], "name": "slow", "p95_latency_ms": 3000},
        {**CANDIDATES[1], "name": "fast", "p95_latency_ms": 1000},
    ]
    assert impl.choose_model(twins, 0.9, 0.8, 5000)["name"] == "fast"


def test_candidate_from_result(tmp_path):
    result = tmp_path / "payg-mini.json"
    result.write_text(
        json.dumps(
            {
                "model": "chat",
                "summary": {
                    "hit_rate": 0.95,
                    "keyword_coverage": 0.8,
                    "p95_latency_ms": 3100,
                    "avg_prompt_tokens": 2000,
                    "avg_completion_tokens": 200,
                },
            }
        ),
        encoding="utf-8",
    )
    candidate = impl.candidate_from_result(result, MINI)
    assert candidate["cost_per_question"] == pytest.approx(0.0024)
    assert candidate["p95_latency_ms"] == 3100
