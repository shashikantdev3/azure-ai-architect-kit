"""Score an agent on what it did, not only on what it said.

Each case in eval/agent_cases.jsonl names the tool calls that are needed, the calls that must
not happen, and facts the answer must contain.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .agent import AgentRun


@dataclass
class AgentCase:
    id: str
    question: str
    expected_calls: dict[str, dict] = field(default_factory=dict)  # tool -> needed arguments
    forbidden_tools: list[str] = field(default_factory=list)
    must_include: list[str] = field(default_factory=list)


def load_cases(path: str | Path) -> list[AgentCase]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [AgentCase(**json.loads(line)) for line in lines if line.strip()]


def _matches(actual: dict | str, expected: dict) -> bool:
    if not isinstance(actual, dict):
        return False
    return all(str(v).lower() in str(actual.get(k, "")).lower() for k, v in expected.items())


def score_case(case: AgentCase, run: AgentRun) -> dict:
    called = [step.tool for step in run.steps]
    right_arguments = [
        any(step.tool == tool and _matches(step.arguments, wanted) for step in run.steps)
        for tool, wanted in case.expected_calls.items()
    ]
    facts = [fact.lower() in run.answer.lower() for fact in case.must_include]
    wasted = [tool for tool in called if tool not in case.expected_calls]
    return {
        "id": case.id,
        "tools_found": all(tool in called for tool in case.expected_calls),
        "arguments_right": all(right_arguments),
        "facts_found": all(facts),
        "no_forbidden_tool": not set(called) & set(case.forbidden_tools),
        "finished": run.status == "answered",
        "wasted_calls": len(wasted),
        "model_calls": run.model_calls,
        "calls": called,
    }


RATES = ("tools_found", "arguments_right", "facts_found", "no_forbidden_tool", "finished")


def summarise(scores: list[dict]) -> dict[str, float]:
    count = len(scores)
    summary = {name: round(sum(s[name] for s in scores) / count, 3) for name in RATES}
    passed = [all(s[name] for name in RATES) for s in scores]
    summary["cases_passed"] = round(sum(passed) / count, 3)
    summary["wasted_calls"] = sum(s["wasted_calls"] for s in scores)
    summary["avg_model_calls"] = round(sum(s["model_calls"] for s in scores) / count, 2)
    return summary
