"""Tests for Task 02.3.

  pytest modules/02-prompts-and-structured-outputs/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import copy
import importlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "structured_starter"
)


def test_schema_has_every_field_required_and_closed():
    schema = impl.answer_schema()
    assert schema["type"] == "object"
    assert set(schema["properties"]) == set(impl.FIELDS)
    assert set(schema["required"]) == set(impl.FIELDS)
    assert schema["additionalProperties"] is False
    assert schema["properties"]["status"]["enum"] == ["answered", "not_in_sources"]
    assert schema["properties"]["citations"]["items"]["type"] == "integer"


def test_own_schema_passes_the_azure_rules():
    assert impl.schema_problems(impl.answer_schema()) == []


def test_response_format_is_strict_json_schema():
    fmt = impl.response_format({"type": "object"})
    assert fmt["type"] == "json_schema"
    assert fmt["json_schema"]["strict"] is True
    assert fmt["json_schema"]["name"] == "fernhollow_answer"
    assert fmt["json_schema"]["schema"] == {"type": "object"}


def test_schema_problems_are_found():
    bad = copy.deepcopy(impl.answer_schema())
    bad["properties"]["answer"]["maxLength"] = 300
    bad["required"].remove("steps")
    bad["properties"]["extra"] = {"type": "object", "properties": {}}
    problems = " | ".join(impl.schema_problems(bad))
    assert "maxLength" in problems
    assert "required" in problems
    assert "additionalProperties" in problems


def test_unsupported_keyword_in_definitions_is_found():
    schema = impl.answer_schema()
    schema["$defs"] = {"short_answer": {"type": "string", "maxLength": 300}}
    assert any("maxLength" in problem for problem in impl.schema_problems(schema))


def test_too_deep_nesting_is_found():
    node = {"type": "object", "properties": {}, "required": [], "additionalProperties": False}
    root = node
    for level in range(6):
        child = {"type": "object", "properties": {}, "required": [], "additionalProperties": False}
        node["properties"]["n"] = child
        node["required"] = ["n"]
        node = child
    assert any("deeper" in p for p in impl.schema_problems(root))


def test_objects_inside_array_items_count_toward_nesting_depth():
    nested = {
        "type": "object",
        "properties": {},
        "required": [],
        "additionalProperties": False,
    }
    for _ in range(4):
        nested = {
            "type": "object",
            "properties": {"child": nested},
            "required": ["child"],
            "additionalProperties": False,
        }
    schema = {
        "type": "object",
        "properties": {"items": {"type": "array", "items": nested}},
        "required": ["items"],
        "additionalProperties": False,
    }
    assert any("deeper" in problem for problem in impl.schema_problems(schema))


GOOD = {
    "status": "answered",
    "answer": "Lock out the turbine first.",
    "steps": ["Stop the turbine", "Apply locks"],
    "safety_warnings": ["Never work alone in the nacelle"],
    "citations": [2, 1, 9],
}


def test_parse_valid_json_drops_unknown_citations():
    out = impl.parse_answer(json.dumps(GOOD), source_count=4)
    assert out["parsed"] is True
    assert out["citations"] == [1, 2]
    assert out["steps"] == GOOD["steps"]


def test_parse_strips_a_code_fence():
    out = impl.parse_answer("```json\n" + json.dumps(GOOD) + "\n```", source_count=4)
    assert out["parsed"] is True


def test_not_in_sources_uses_the_exact_refusal():
    reply = {**GOOD, "status": "not_in_sources", "answer": "Probably 12 m/s."}
    out = impl.parse_answer(json.dumps(reply), source_count=4)
    assert out["answer"] == impl.NO_ANSWER
    assert out["citations"] == []
    assert out["steps"] == []


def test_plain_text_falls_back_with_citations():
    out = impl.parse_answer("Change the oil every 30 months [1]. See also [7].", source_count=4)
    assert out["parsed"] is False
    assert out["status"] == "answered"
    assert out["citations"] == [1]
    assert out["answer"].startswith("Change the oil")


def test_wrong_shape_or_types_fall_back():
    wrong = [{**GOOD, "extra": 1}, {**GOOD, "citations": ["1"]}, {**GOOD, "status": "ok"}]
    for reply in (*wrong, 5, None, [GOOD]):  # the last three are valid JSON, but no form
        assert impl.parse_answer(json.dumps(reply), source_count=4)["parsed"] is False


def test_boolean_citations_are_not_integers():
    reply = {**GOOD, "citations": [True]}
    assert impl.parse_answer(json.dumps(reply), source_count=4)["parsed"] is False


def test_malformed_json_falls_back_without_raising():
    out = impl.parse_answer('{"status":', source_count=4)
    assert out["parsed"] is False
    assert out["status"] == "answered"


def test_oversized_numbers_fall_back_without_raising():
    large_number = "9" * 5000
    json_reply = '{"number": ' + large_number + "}"
    text_reply = "Source [" + large_number + "] and [1]."
    assert impl.parse_answer(json_reply, source_count=4)["parsed"] is False
    result = impl.parse_answer(text_reply, source_count=4)
    assert result["parsed"] is False
    assert result["citations"] == [1]


def test_refusal_text_and_empty_text():
    for text in ("I don't know. Not covered.", "", "   "):
        out = impl.parse_answer(text, source_count=4)
        assert out["status"] == "not_in_sources"
        assert out["answer"] == impl.NO_ANSWER
