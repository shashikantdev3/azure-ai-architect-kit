"""Tests for Task 10.3.

  pytest modules/10-observability/starter -q                        # your slo_starter.py
  STARTER_IMPL=solution pytest modules/10-observability/starter -q  # solution.py (CI)
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "slo_starter"
)


def request(ms=100, status=200, count=1, filtered=False) -> dict:
    return {"ms": ms, "status": status, "count": count, "filtered": filtered}


@pytest.mark.parametrize(
    ("record", "failed"),
    [
        (request(), False),
        (request(status=500), True),
        (request(status=503), True),
        (request(status=429), True),
        (request(status=422), False),
        (request(status=400, filtered=True), False),
    ],
)
def test_what_counts_as_a_failure(record, failed):
    assert impl.is_failure(record) is failed


def test_success_rate_uses_the_count():
    assert impl.success_rate([request(count=9), request(status=500)]) == pytest.approx(0.9)
    assert impl.success_rate([request(), request(status=500, count=9)]) == pytest.approx(0.1)
    assert impl.success_rate([]) == 1.0


def test_p95_is_not_the_average():
    records = [request(ms=100) for _ in range(94)] + [request(ms=9000) for _ in range(6)]
    assert impl.p95(records) == 9000


def test_p95_uses_the_count():
    assert impl.p95([request(ms=9000), request(ms=200, count=99)]) == 200
    assert impl.p95([request(ms=9000, count=10), request(ms=200, count=90)]) == 9000
    assert impl.p95([]) == 0.0


@pytest.mark.parametrize(("failed", "left"), [(0, 1.0), (4, 0.6), (10, 0.0), (20, -1.0)])
def test_error_budget(failed, left):
    records = [request(count=1000 - failed), request(status=500, count=failed)]
    assert impl.budget_left(records, target=0.99) == pytest.approx(left)


def test_no_traffic_costs_no_budget():
    assert impl.budget_left([], target=0.99) == 1.0
