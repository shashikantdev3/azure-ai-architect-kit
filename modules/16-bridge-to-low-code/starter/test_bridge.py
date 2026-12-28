"""Tests for Task 16.2.

  pytest modules/16-bridge-to-low-code/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import importlib
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "bridge_starter"
)


def tool(name="find_parts", required=(), **inputs):
    schema = {"type": "object", "properties": inputs, "required": list(required)}
    return {"name": name, "description": "Find spare parts by name.", "inputSchema": schema}


TEXT = {"type": "string", "description": "Part name"}


# --- 1. tool_problems ---


def test_a_good_tool_has_no_problems():
    assert impl.tool_problems(tool(query=TEXT)) == []


@pytest.mark.parametrize(
    ("part", "problem"),
    [
        ({"type": "string"}, "no description"),
        ({"$ref": "#/$defs/Site", "description": "Site"}, "reference"),
        ({"type": ["string", "null"], "description": "Site"}, "several types"),
        ({"type": "integer", "exclusiveMinimum": 0, "description": "How many"}, "number limit"),
        ({"type": "string", "enum": ["open", "done"], "description": "Status"}, "fixed values"),
    ],
)
def test_each_known_problem_is_found(part, problem):
    assert impl.tool_problems(tool(x=part)) == [f"x: {problem}"]


def test_fixed_values_are_fine_when_the_description_names_them():
    part = {"type": "string", "enum": ["open", "done"], "description": "Status: open or done"}
    assert impl.tool_problems(tool(status=part)) == []
    numbers = {"type": "integer", "enum": [1, 2], "description": "Floor: 1 or 2"}
    assert impl.tool_problems(tool(floor=numbers)) == []


def test_true_and_false_are_not_numbers():
    part = {"type": "integer", "minimum": 0, "exclusiveMinimum": True, "description": "How many"}
    assert impl.tool_problems(tool(limit=part)) == []


def test_nested_inputs_are_checked_and_several_problems_reported():
    inner = {"type": ["integer", "null"]}
    outer = {"type": "object", "description": "Filter", "properties": {"limit": inner}}
    problems = impl.tool_problems(tool(query=TEXT, filter=outer))
    assert sorted(problems) == ["filter.limit: no description", "filter.limit: several types"]


# --- 2. contract_breaks ---


def test_additions_break_nothing():
    old = [tool(query=TEXT, required=["query"])]
    new = [tool(query=TEXT, site=TEXT, required=["query"]), tool("get_turbine")]
    assert impl.contract_breaks(old, new) == []


def test_a_rename_is_a_break():
    assert impl.contract_breaks([tool()], [tool("search_parts")]) == ["find_parts: gone"]
    renamed = impl.contract_breaks([tool(query=TEXT)], [tool(text=TEXT)])
    assert renamed == ["find_parts.query: gone"]


def test_another_type_and_a_new_duty_are_breaks():
    old = [tool(query=TEXT, limit=TEXT, required=["query"])]
    number = TEXT | {"type": "integer"}
    new = [tool(query=TEXT, limit=number, required=["query"])]
    assert impl.contract_breaks(old, new) == ["find_parts.limit: another type"]
    new = [tool(query=TEXT, limit=TEXT, site=TEXT, required=["query", "limit", "site"])]
    assert sorted(impl.contract_breaks(old, new)) == [
        "find_parts.limit: required now",
        "find_parts.site: required now",
    ]


# --- 3. page ---

ROWS = [{"part": f"Bolt {n}"} for n in range(10)]


def test_everything_fits():
    assert impl.page(ROWS, 0, 10_000) == {"rows": ROWS, "total": 10, "next": None}


def test_following_next_returns_every_row_once():
    start, seen = 0, []
    while start is not None:
        part = impl.page(ROWS, start, 70)
        assert len(json.dumps(part["rows"], ensure_ascii=False).encode()) <= 70
        seen += part["rows"]
        start = part["next"]
    assert seen == ROWS


def test_bytes_are_counted_not_letters():
    rows = [{"part": "ü" * 20}, {"part": "ü" * 20}]
    # Each row has 32 letters but 52 bytes.
    assert impl.page(rows, 0, 70)["next"] == 1


def test_a_row_that_never_fits_is_an_error():
    with pytest.raises(ValueError):
        impl.page(ROWS, 0, 5)
