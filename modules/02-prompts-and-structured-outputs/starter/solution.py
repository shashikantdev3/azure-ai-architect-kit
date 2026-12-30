"""Reference answer for Task 02.3. Try structured_starter.py first.

Schema rules follow "Structured outputs" on Learn (page dated 2026-08-24):
https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs
"""

from __future__ import annotations

import json
import re

NO_ANSWER = "I don't know. The Fernhollow documents I can search do not cover that question."

# Keywords Azure structured outputs does not support (Learn, 2026-08-24).
UNSUPPORTED_KEYWORDS = {
    "minLength", "maxLength", "pattern", "format",
    "minimum", "maximum", "multipleOf",
    "patternProperties", "unevaluatedProperties", "propertyNames",
    "minProperties", "maxProperties",
    "unevaluatedItems", "contains", "minContains", "maxContains",
    "minItems", "maxItems", "uniqueItems",
}  # fmt: skip
MAX_DEPTH = 5
MAX_PROPERTIES = 100
FIELDS = ("status", "answer", "steps", "safety_warnings", "citations")


def answer_schema() -> dict:
    """The shape of a Fernhollow answer that code (and a mobile app) can rely on."""
    text_list = {"type": "array", "items": {"type": "string"}}
    return {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["answered", "not_in_sources"],
                "description": "not_in_sources when the sources do not answer the question.",
            },
            "answer": {"type": "string", "description": "One or two sentences."},
            "steps": {**text_list, "description": "Numbered procedure steps, or empty."},
            "safety_warnings": {
                **text_list,
                "description": "Safety rules from the sources that apply, or empty.",
            },
            "citations": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Source numbers used, for example [1, 3].",
            },
        },
        "required": list(FIELDS),
        "additionalProperties": False,
    }


def response_format(schema: dict, name: str = "fernhollow_answer") -> dict:
    """The Chat Completions response_format for strict structured output."""
    return {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}}


def schema_problems(schema: dict) -> list[str]:
    """Problems that would make Azure reject the schema in strict mode."""
    problems: list[str] = []
    if "anyOf" in schema:
        problems.append("the root object cannot be anyOf")
    counter = {"properties": 0}

    def walk(node: object, path: str, parent_object_depth: int) -> None:
        if not isinstance(node, dict):
            return
        for key in node:
            if key in UNSUPPORTED_KEYWORDS:
                problems.append(f"{path}: '{key}' is not supported")
        object_depth = parent_object_depth
        if node.get("type") == "object":
            object_depth += 1
            if object_depth > MAX_DEPTH:
                problems.append(f"{path}: nested deeper than {MAX_DEPTH} levels")
            props = node.get("properties", {})
            counter["properties"] += len(props)
            if node.get("additionalProperties") is not False:
                problems.append(f"{path}: needs additionalProperties: false")
            missing = sorted(set(props) - set(node.get("required", [])))
            if missing:
                problems.append(f"{path}: every property must be required, missing {missing}")
            for name, child in props.items():
                walk(child, f"{path}.{name}", object_depth)
        if "items" in node:
            walk(node["items"], f"{path}[]", object_depth)
        for option in node.get("anyOf", []):
            walk(option, f"{path}(anyOf)", object_depth)
        for name, definition in node.get("$defs", {}).items():
            walk(definition, f"{path}.$defs.{name}", 0)

    walk(schema, "$", 0)
    if counter["properties"] > MAX_PROPERTIES:
        problems.append(f"more than {MAX_PROPERTIES} properties in total")
    return problems


def _strip_fences(text: str) -> str:
    text = text.strip()
    match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.S)
    return match.group(1) if match else text


def _valid(data: object) -> bool:
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        return False
    lists_ok = all(
        isinstance(data[k], list) and all(isinstance(i, str) for i in data[k])
        for k in ("steps", "safety_warnings")
    )
    return (
        data["status"] in ("answered", "not_in_sources")
        and isinstance(data["answer"], str)
        and lists_ok
        and isinstance(data["citations"], list)
        and all(isinstance(i, int) and not isinstance(i, bool) for i in data["citations"])
    )


def parse_answer(text: str, source_count: int) -> dict:
    """Parse a model reply into an answer dict. Never raises.

    - Valid JSON that matches the schema: keep it, drop citations that point at no source.
    - status not_in_sources: the answer becomes the exact NO_ANSWER text.
    - Anything else (plain text, broken JSON, wrong shape): fall back to the text itself,
      with citations taken from [n] markers, and parsed=False so callers can count it.
    """
    try:
        data = json.loads(_strip_fences(text))
    except (ValueError, TypeError, RecursionError):
        data = None
    if _valid(data):
        out = dict(data)
        out["citations"] = sorted({c for c in data["citations"] if 1 <= c <= source_count})
        if out["status"] == "not_in_sources":
            out.update(answer=NO_ANSWER, steps=[], citations=[])
        out["parsed"] = True
        return out
    plain = (text or "").strip()
    refused = not plain or plain.lower().startswith("i don't know")
    citations = set()
    for number in re.findall(r"\[(\d+)\]", plain):
        try:
            citation = int(number)
        except ValueError:
            continue
        if 1 <= citation <= source_count:
            citations.add(citation)
    return {
        "status": "not_in_sources" if refused else "answered",
        "answer": NO_ANSWER if refused else plain,
        "steps": [],
        "safety_warnings": [],
        "citations": [] if refused else sorted(citations),
        "parsed": False,
    }
