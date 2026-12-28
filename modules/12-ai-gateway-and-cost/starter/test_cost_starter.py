"""Tests for Task 12.2.

  pytest modules/12-ai-gateway-and-cost/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "cost_starter"
)


def line(team="office", model="mini", tokens_in=2000, cached=0, out=150, status=200) -> dict:
    counts = {"in": tokens_in, "cached": cached, "out": out}
    return {"team": team, "model": model, "status": status, **counts}


def test_one_question():
    assert impl.cost(line()) == pytest.approx(0.002175)
    assert impl.cost(line(model="luna")) == pytest.approx(0.000275)


def test_cached_tokens_are_cheaper():
    assert impl.cost(line(cached=1500)) == pytest.approx(0.0011625)


def test_a_refused_call_is_free():
    assert impl.cost(line(status=429)) == 0


def test_the_bill_adds_up():
    log = [line("office"), line("jobs"), line("jobs"), line("jobs"), line("jobs", status=429)]
    result = impl.bill(log, fixed_cost=100)
    assert result["office"] == pytest.approx(0.002175 + 25)
    assert result["jobs"] == pytest.approx(3 * 0.002175 + 75)


def test_the_bill_without_successful_calls():
    log = [line("office", status=429), line("jobs", status=403)]
    assert impl.bill(log, fixed_cost=10) == {"office": 5, "jobs": 5}
    assert impl.bill([], fixed_cost=10) == {}


@pytest.mark.parametrize(
    ("used_minute", "used_month", "answer"),
    [
        (0, 0, 200),
        (8_000, 0, 200),  # exactly at the limit
        (8_001, 0, 429),
        (0, 98_001, 403),
        (8_001, 98_001, 403),  # both: waiting a minute would not help
    ],
)
def test_the_status_tells_the_caller_what_to_do(used_minute, used_month, answer):
    assert impl.status(2_000, used_minute, used_month, 10_000, 100_000) == answer


def test_reserved_capacity():
    assert not impl.reserved_pays_off(15.0, token_bill_per_month=3_893)
    assert impl.reserved_pays_off(15.0, token_bill_per_month=12_000)
