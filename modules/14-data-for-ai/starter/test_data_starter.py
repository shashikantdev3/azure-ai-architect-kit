"""Tests for Task 14.2.

  pytest modules/14-data-for-ai/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "data_starter"
)


def test_the_plan_has_three_kinds_of_work():
    source = {"oil": "a1", "crane": "b2", "blades": "c1"}
    ledger = {"oil": "a1", "crane": "b1", "old-policy": "d1"}
    assert impl.plan(source, ledger) == {
        "new": ["blades"],
        "changed": ["crane"],
        "deleted": ["old-policy"],
    }
    assert impl.plan(source, source) == {"new": [], "changed": [], "deleted": []}


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("Ask mia.berg@fernhollow.example today.", "Ask [email] today."),
        ("Call +44 20 7946 0958 now", "Call [phone] now"),
        ("Call +44-2079460958.", "Call [phone]."),
        ("Call +49 170 1234 5678 9 today", "Call [phone] today"),
        ("T-07 at 15 m/s, 2,000 EUR, FH-GBX-FLT-08", "T-07 at 15 m/s, 2,000 EUR, FH-GBX-FLT-08"),
        ("Add +5 degrees", "Add +5 degrees"),
    ],
)
def test_personal_data_is_removed_and_facts_stay(before, after):
    assert impl.redact(before) == after


def test_an_uneven_key_is_visible():
    records = [{"site": "Harrow Fell", "id": n, "country": "UK"} for n in range(3)]
    records.append({"site": "Saltmarsh", "id": 3, "country": "UK"})
    assert impl.biggest_share(records, "country") == 1.0
    assert impl.biggest_share(records, "site") == 0.75
    assert impl.biggest_share(records, "id") == 0.25
    assert impl.biggest_share([], "id") == 0.0


def test_old_records_expire_unless_the_law_says_keep():
    day, now = 86_400, 1_800_000_000
    records = [
        {"id": "today", "created": now, "legal_hold": False},
        {"id": "exactly-30", "created": now - 30 * day, "legal_hold": False},
        {"id": "old", "created": now - 31 * day, "legal_hold": False},
        {"id": "held", "created": now - 900 * day, "legal_hold": True},
    ]
    assert impl.expired(records, now, keep_days=30) == ["old"]
