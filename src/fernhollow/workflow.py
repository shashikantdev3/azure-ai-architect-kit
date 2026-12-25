"""A maintenance visit plan: specialist agents, hard rules in code, and a person who decides.

    plan_visit     diagnosis agent -> parts agent and safety agent (in parallel) -> rules -> waiting
    decide         a person approves or rejects, minutes or days later, in another process
    publish        runs once, and only for an approved plan

The state lives in a small SQLite file, so nothing is lost while the workflow waits. In Azure
that would be Cosmos DB or a workflow engine. See modules/07-multi-agent-and-approval.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta

from .agent import AgentRun, Tool, ToolModel, run_agent
from .fleet import get_turbine
from .technician import INSTRUCTIONS

CLIMB_LIMIT_MS = 15.0  # SAF-005: no climbing above this wind speed at hub height
VALID_FOR = timedelta(hours=72)

# Each specialist gets only the tools it needs.
SPECIALISTS = {
    "diagnosis": ("Find out what is wrong with the turbine.", ("get_turbine", "search_manuals")),
    "parts": ("Find the spare parts for the visit, their price and stock.", ("find_parts",)),
    "safety": ("List the safety rules for the visit.", ("search_manuals",)),
}


class DecisionError(ValueError):
    """The decision was refused. The message is safe to show."""


@dataclass
class Visit:
    id: str
    turbine_id: str
    requested_by: str
    expires_at: str
    status: str = "waiting"  # waiting, blocked, approved, rejected, expired or published
    findings: dict[str, str] = field(default_factory=dict)
    blockers: list[str] = field(default_factory=list)
    history: list[str] = field(default_factory=list)
    approved_code: str = ""  # the exact plan that a person said yes to
    version: int = 0

    @property
    def code(self) -> str:
        """Short fingerprint of the plan. It changes when the plan changes."""
        plan = json.dumps([self.id, self.turbine_id, self.findings], sort_keys=True)
        return hashlib.sha256(plan.encode()).hexdigest()[:8]

    def log(self, now: datetime, text: str) -> None:
        self.history.append(f"{now.isoformat(timespec='seconds')} {text}")


class VisitStore:
    """Saves visits. A save fails if somebody else changed the visit after you read it."""

    def __init__(self, path: str) -> None:
        self._db = sqlite3.connect(path)
        with self._db:
            self._db.execute("CREATE TABLE IF NOT EXISTS visits (id PRIMARY KEY, version, body)")
            self._db.execute("CREATE TABLE IF NOT EXISTS calendar (visit_id PRIMARY KEY, body)")

    def close(self) -> None:
        self._db.close()

    def add(self, visit: Visit) -> None:
        with self._db:
            self._insert(visit)

    def get(self, visit_id: str) -> Visit:
        row = self._db.execute("SELECT body FROM visits WHERE id = ?", (visit_id,)).fetchone()
        if row is None:
            raise DecisionError(f"There is no visit '{visit_id}'.")
        return Visit(**json.loads(row[0]))

    def all(self) -> list[Visit]:
        rows = self._db.execute("SELECT body FROM visits ORDER BY rowid")
        return [Visit(**json.loads(row[0])) for row in rows]

    def save(self, visit: Visit) -> None:
        with self._db:
            self._update(visit)

    def publish(self, visit: Visit) -> None:
        """Change the status and write to the calendar together: both happen, or neither."""
        with self._db:
            self._update(visit)
            entry = (visit.id, json.dumps(visit.findings))
            self._db.execute("INSERT INTO calendar VALUES (?, ?)", entry)

    def calendar(self) -> list[str]:
        return [row[0] for row in self._db.execute("SELECT visit_id FROM calendar")]

    def _insert(self, visit: Visit) -> None:
        body = json.dumps(asdict(visit))
        self._db.execute("INSERT INTO visits VALUES (?, ?, ?)", (visit.id, visit.version, body))

    def _update(self, visit: Visit) -> None:
        read_version, visit.version = visit.version, visit.version + 1
        changed = self._db.execute(
            "UPDATE visits SET version = ?, body = ? WHERE id = ? AND version = ?",
            (visit.version, json.dumps(asdict(visit)), visit.id, read_version),
        ).rowcount
        if not changed:
            raise DecisionError("Somebody else changed this visit. Read it again, then decide.")


def ask(name: str, model: ToolModel, tools: list[Tool], question: str) -> AgentRun:
    """Run one specialist with its own task and only its own tools."""
    task, allowed = SPECIALISTS[name]
    mine = [tool for tool in tools if tool.name in allowed]
    return run_agent(model, mine, question, system=f"{INSTRUCTIONS}\n\nYour task: {task}")


def find_blockers(turbine: dict, runs: dict[str, AgentRun]) -> list[str]:
    """Rules that nobody can approve away. They are code, not a sentence in a prompt."""
    blockers = []
    wind = turbine["wind_speed_ms"]
    if wind > CLIMB_LIMIT_MS:
        blockers.append(f"Wind is {wind} m/s. Climbing stops above {CLIMB_LIMIT_MS:g} m/s.")
    for name, run in runs.items():
        if run.status != "answered":
            blockers.append(f"The {name} specialist did not finish.")
    return blockers


def plan_visit(
    store: VisitStore,
    model_for: Callable[[], ToolModel],
    tools: list[Tool],
    turbine_id: str,
    requested_by: str,
    now: datetime | None = None,
) -> Visit:
    now = now or datetime.now(UTC)
    turbine = get_turbine(turbine_id)  # fail early, before any model call
    first = ask("diagnosis", model_for(), tools, f"Why does {turbine['id']} need a visit?")
    questions = {
        "parts": f"Which spare part is in stock for this problem? {first.answer[:600]}",
        "safety": "How do we apply lockout, and what are the wind speed limits for climbing?",
    }
    with ThreadPoolExecutor(max_workers=len(questions)) as pool:
        futures = {n: pool.submit(ask, n, model_for(), tools, q) for n, q in questions.items()}
        runs = {"diagnosis": first} | {name: future.result() for name, future in futures.items()}

    visit = Visit(
        id=f"V-{uuid.uuid4().hex[:6]}",
        turbine_id=turbine["id"],
        requested_by=requested_by,
        expires_at=(now + VALID_FOR).isoformat(timespec="seconds"),
        findings={name: run.answer for name, run in runs.items()},
        blockers=find_blockers(turbine, runs),
    )
    visit.status = "blocked" if visit.blockers else "waiting"
    calls = sum(run.model_calls for run in runs.values())
    visit.log(now, f"planned by {requested_by}: {visit.status}, {calls} model calls")
    store.add(visit)
    return visit


def decide(
    store: VisitStore,
    visit_id: str,
    person: str,
    approved: bool,
    code: str,
    now: datetime | None = None,
) -> Visit:
    """Record one decision. `code` proves which version of the plan the person read."""
    now = now or datetime.now(UTC)
    visit = store.get(visit_id)
    if visit.status != "waiting":
        raise DecisionError(f"This visit is {visit.status}. There is nothing to decide.")
    if now > datetime.fromisoformat(visit.expires_at):
        visit.status = "expired"
        visit.log(now, "expired before a decision")
        store.save(visit)
        raise DecisionError("The plan is too old: wind and stock have changed. Plan it again.")
    if person.casefold() == visit.requested_by.casefold():
        raise DecisionError("You asked for this visit, so somebody else must decide.")
    if code != visit.code:
        raise DecisionError("The code does not match this plan. Read the plan again.")
    visit.status = "approved" if approved else "rejected"
    visit.approved_code = visit.code if approved else ""
    visit.log(now, f"{visit.status} by {person}")
    store.save(visit)
    return visit


def add_note(
    store: VisitStore, visit_id: str, person: str, text: str, now: datetime | None = None
) -> Visit:
    """Change the plan. The code changes with it, so an earlier yes no longer counts."""
    visit = store.get(visit_id)
    if visit.status not in ("waiting", "approved"):
        raise DecisionError(f"This visit is {visit.status}. Its plan cannot change any more.")
    name = f"note by {person}"
    visit.findings[name] = f"{visit.findings.get(name, '')}\n{text}".strip()
    visit.log(now or datetime.now(UTC), name)
    store.save(visit)
    return visit


def publish(store: VisitStore, visit_id: str, now: datetime | None = None) -> bool:
    """Put an approved visit in the calendar. Returns False if it was already there.

    Days can pass after the yes, so the plan and its age are checked again here.
    """
    now = now or datetime.now(UTC)
    visit = store.get(visit_id)
    if visit.status == "published":
        return False
    if visit.status != "approved":
        raise DecisionError(f"This visit is {visit.status}. Only an approved visit goes out.")
    if visit.code != visit.approved_code:
        raise DecisionError("The plan changed after the approval. Plan the visit again.")
    if now > datetime.fromisoformat(visit.expires_at):
        visit.status = "expired"
        visit.log(now, "expired before it was published")
        store.save(visit)
        raise DecisionError("The approval is too old: wind and stock have changed. Plan it again.")
    visit.status = "published"
    visit.log(now, "published to the calendar")
    store.publish(visit)
    return True
