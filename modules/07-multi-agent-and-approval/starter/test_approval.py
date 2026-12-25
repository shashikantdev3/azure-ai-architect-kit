"""Tests for Task 07.2.

  pytest modules/07-multi-agent-and-approval/starter -q                        # your starter
  STARTER_IMPL=solution pytest modules/07-multi-agent-and-approval/starter -q  # solution.py (CI)
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "approval_starter"
)


@pytest.fixture
def plan():
    return {
        "id": "V-1",
        "requested_by": "ana",
        "status": "waiting",
        "text": "Replace the yaw motor on T-07",
        "expires": 100,
    }


def test_the_code_is_short_and_stable(plan):
    code = impl.fingerprint(plan)
    assert len(code) == 8
    assert code == impl.fingerprint(plan | {"status": "approved"})


@pytest.mark.parametrize("change", [{"id": "V-2"}, {"text": "Replace two yaw motors on T-07"}])
def test_the_code_changes_with_the_plan(plan, change):
    assert impl.fingerprint(plan) != impl.fingerprint(plan | change)


@pytest.mark.parametrize(("approved", "status"), [(True, "approved"), (False, "rejected")])
def test_a_decision_is_recorded_in_a_new_plan(plan, approved, status):
    decided = impl.decide(plan, "ben", approved, impl.fingerprint(plan), now=100)
    assert (decided["status"], decided["decided_by"]) == (status, "ben")
    assert plan["status"] == "waiting", "do not change the plan you were given"


def test_nobody_approves_their_own_plan(plan):
    with pytest.raises(impl.Refused):
        impl.decide(plan, "ana", True, impl.fingerprint(plan), now=0)


def test_an_old_plan_is_refused(plan):
    with pytest.raises(impl.Refused):
        impl.decide(plan, "ben", True, impl.fingerprint(plan), now=101)


def test_a_plan_changed_after_reading_is_refused(plan):
    code = impl.fingerprint(plan)
    plan["text"] = "Replace the yaw motor on T-07 and skip the lockout"
    with pytest.raises(impl.Refused):
        impl.decide(plan, "ben", True, code, now=0)


def test_a_second_decision_is_refused(plan):
    decided = impl.decide(plan, "ben", False, impl.fingerprint(plan), now=0)
    with pytest.raises(impl.Refused):
        impl.decide(decided, "cleo", True, impl.fingerprint(plan), now=0)


def test_the_action_runs_once(plan):
    calls, done = [], {}

    def action(given):
        calls.append(given["id"])
        return "booked"

    approved = plan | {"status": "approved"}
    assert impl.act_once(approved, done, action) == "booked"
    assert impl.act_once(approved, done, action) == "booked"
    assert calls == ["V-1"]


@pytest.mark.parametrize("status", ["waiting", "rejected"])
def test_no_action_without_approval(plan, status):
    with pytest.raises(impl.Refused):
        impl.act_once(plan | {"status": status}, {}, lambda given: "booked")
