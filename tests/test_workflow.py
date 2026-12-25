"""The visit workflow: specialists, hard rules, decisions, saved state and publishing once."""

import json
from datetime import UTC, datetime, timedelta

import pytest

from fernhollow.agent import ModelTurn
from fernhollow.agent_models import StubToolChat
from fernhollow.fleet import NotFound
from fernhollow.technician import technician_tools
from fernhollow.workflow import (
    VALID_FOR,
    DecisionError,
    VisitStore,
    add_note,
    decide,
    plan_visit,
    publish,
)

NOW = datetime(2027, 1, 4, 8, 0, tzinfo=UTC)


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "visits.db")


@pytest.fixture
def store(path):
    opened = VisitStore(path)
    yield opened
    opened.close()


def plan(store, turbine="T-07", model=StubToolChat):
    return plan_visit(store, model, technician_tools(), turbine, "ana", now=NOW)


def test_specialists_add_their_findings_and_the_plan_waits(store):
    visit = plan(store)
    assert set(visit.findings) == {"diagnosis", "parts", "safety"}
    assert "Y-310" in visit.findings["diagnosis"]
    assert visit.status == "waiting"
    assert store.calendar() == []


def test_each_specialist_sees_only_its_own_tools(store):
    offered = []

    class Spy:
        def turn(self, messages, tools):
            task = messages[0]["content"].rsplit("Your task: ", 1)[1]
            offered.append((task.split()[0], [t["function"]["name"] for t in tools]))
            return ModelTurn(text="done")

    plan(store, model=Spy)
    assert dict(offered) == {"Find": ["find_parts"], "List": []}  # no manual search in this test
    assert ("Find", ["get_turbine"]) in offered


def test_high_wind_blocks_the_plan_and_nobody_can_approve_it(store):
    visit = plan(store, "T-11")
    assert visit.status == "blocked"
    assert "16.2 m/s" in visit.blockers[0]
    with pytest.raises(DecisionError, match="blocked"):
        decide(store, visit.id, "ben", True, visit.code, now=NOW)


def test_a_specialist_that_does_not_finish_blocks_the_plan(store):
    class Endless:
        def turn(self, messages, tools):
            turn = StubToolChat().turn([{"role": "user", "content": "T-07"}], tools)
            return turn if turn.calls else ModelTurn(text="done")

    visit = plan(store, model=Endless)
    assert visit.blockers == ["The diagnosis specialist did not finish."]


def test_an_unknown_turbine_fails_before_any_model_call(store):
    with pytest.raises(NotFound):
        plan(store, "T-99", model=lambda: pytest.fail("the model was called"))
    assert store.all() == []


def test_a_decision_survives_a_restart(path):
    first = VisitStore(path)
    visit = plan(first)
    first.close()
    second = VisitStore(path)
    later = NOW + timedelta(days=2)
    decided = decide(second, visit.id, "ben", True, visit.code, now=later)
    assert decided.status == second.get(visit.id).status == "approved"
    assert decided.history[-1] == "2027-01-06T08:00:00+00:00 approved by ben"
    second.close()


@pytest.mark.parametrize(
    ("person", "code", "wait", "message"),
    [
        ("Ana", None, timedelta(0), "somebody else must decide"),
        ("ben", "00000000", timedelta(0), "does not match"),
        ("ben", None, VALID_FOR + timedelta(seconds=1), "too old"),
    ],
)
def test_refused_decisions(store, person, code, wait, message):
    visit = plan(store)
    with pytest.raises(DecisionError, match=message):
        decide(store, visit.id, person, True, code or visit.code, now=NOW + wait)
    assert store.get(visit.id).status != "approved"


def test_the_code_changes_when_the_plan_changes(store):
    visit = plan(store)
    before = visit.code
    visit.findings["parts"] += " Also order a second motor."
    assert visit.code != before


def test_only_an_approved_visit_is_published_and_only_once(store):
    visit = plan(store)
    with pytest.raises(DecisionError, match="Only an approved visit"):
        publish(store, visit.id, now=NOW)
    decide(store, visit.id, "ben", True, visit.code, now=NOW)
    assert publish(store, visit.id, now=NOW) is True
    assert publish(store, visit.id, now=NOW) is False
    assert store.calendar() == [visit.id]


def test_an_approval_does_not_cover_a_plan_that_changed_afterwards(store):
    visit = plan(store)
    decide(store, visit.id, "ben", True, visit.code, now=NOW)
    add_note(store, visit.id, "ana", "Bring two more people.", now=NOW)
    with pytest.raises(DecisionError, match="changed after the approval"):
        publish(store, visit.id, now=NOW)
    assert store.calendar() == []


def test_a_published_plan_cannot_change(store):
    visit = plan(store)
    decide(store, visit.id, "ben", True, visit.code, now=NOW)
    publish(store, visit.id, now=NOW)
    with pytest.raises(DecisionError, match="cannot change"):
        add_note(store, visit.id, "ana", "Bring two more people.", now=NOW)


def test_an_old_approval_is_not_published(store):
    visit = plan(store)
    decide(store, visit.id, "ben", True, visit.code, now=NOW)
    with pytest.raises(DecisionError, match="too old"):
        publish(store, visit.id, now=NOW + VALID_FOR + timedelta(seconds=1))
    assert (store.get(visit.id).status, store.calendar()) == ("expired", [])


def test_a_rejected_visit_stays_rejected(store):
    visit = plan(store)
    decide(store, visit.id, "ben", False, visit.code, now=NOW)
    with pytest.raises(DecisionError, match="rejected"):
        decide(store, visit.id, "cleo", True, visit.code, now=NOW)


def test_two_people_cannot_change_the_same_version(store):
    visit = plan(store)
    mine, yours = store.get(visit.id), store.get(visit.id)
    mine.status = "approved"
    store.save(mine)
    yours.status = "rejected"
    with pytest.raises(DecisionError, match="Somebody else changed"):
        store.save(yours)
    assert store.get(visit.id).status == "approved"
    assert json.dumps(store.get(visit.id).version) == "1"
