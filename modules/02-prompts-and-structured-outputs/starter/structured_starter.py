"""Task 02.3: a structured answer the code can trust, and a safe way to read it.

Fill in the functions marked TODO. The page of the module has a test command for each part.
schema_problems is extra. This runs all tests, also the ones for schema_problems:

  pytest modules/02-prompts-and-structured-outputs/starter -x

The reference answer is in solution.py. Try first.
Rules for strict schemas on Azure:
https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs
"""

from __future__ import annotations

import json
import re

NO_ANSWER = "I don't know. The Fernhollow documents I can search do not cover that question."

# Keywords Azure structured outputs does not support (Learn, page dated 2026-08-24).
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
    """Return the strict JSON schema for Fernhollow answers.

    status          string, enum "answered" or "not_in_sources"
    answer          string
    steps           array of strings
    safety_warnings array of strings
    citations       array of integers

    Remember additionalProperties: false. Descriptions help the model.
    """
    text_list = {"type": "array", "items": {"type": "string"}}
    return {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["answered", "not_in_sources"],
                "description": "not_in_sources when the sources do not answer the question.",
            },
            "answer": {"type": "string", "description": "A concise answer."},
            "steps": {**text_list, "description": "Procedure steps, or empty."},
            "safety_warnings": {
                **text_list,
                "description": "Applicable safety rules from the sources, or empty.",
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
    """Return the Chat Completions response_format for strict structured output."""
    return {
        "type": "json_schema",
        "json_schema": {"name": name, "strict": True, "schema": schema},
    }


def schema_problems(schema: dict) -> list[str]:
    """Return problems that would make Azure reject the schema.

    Check: unsupported keywords anywhere; every object has additionalProperties false and
    lists all its properties in required; objects nested at most MAX_DEPTH levels; at most
    MAX_PROPERTIES properties in total; the root is not anyOf. Empty list = fine.
    Name the field and the rule in each problem, for example "$.a: 'pattern' is not supported"
    or "$.n: nested deeper than 5 levels".
    """
    if not isinstance(schema, dict):
        return ["$: schema must be an object"]

    problems: list[str] = []
    if "anyOf" in schema:
        problems.append("the root object cannot be anyOf")
    property_count = 0

    def walk(node: object, path: str, parent_object_depth: int) -> None:
        nonlocal property_count
        if not isinstance(node, dict):
            return

        for key in node:
            if key in UNSUPPORTED_KEYWORDS:
                problems.append(f"{path}: '{key}' is not supported")

        schema_type = node.get("type")
        is_object = (
            schema_type == "object"
            or (isinstance(schema_type, list) and "object" in schema_type)
            or "properties" in node
        )
        object_depth = parent_object_depth
        if is_object:
            object_depth += 1
            if object_depth > MAX_DEPTH:
                problems.append(f"{path}: nested deeper than {MAX_DEPTH} levels")

            properties = node.get("properties", {})
            if not isinstance(properties, dict):
                problems.append(f"{path}: properties must be an object")
                properties = {}
            property_count += len(properties)

            required = node.get("required", [])
            if not isinstance(required, list):
                problems.append(f"{path}: required must be an array")
                required = []
            required_names = {name for name in required if isinstance(name, str)}
            if len(required_names) != len(required):
                problems.append(f"{path}: required must contain property names")
            missing = sorted(set(properties) - required_names)
            if missing:
                problems.append(f"{path}: every property must be required, missing {missing}")
            if node.get("additionalProperties") is not False:
                problems.append(f"{path}: needs additionalProperties: false")

            for name, child in properties.items():
                walk(child, f"{path}.{name}", object_depth)

        if "items" in node:
            walk(node["items"], f"{path}[]", object_depth)
        alternatives = node.get("anyOf", [])
        if isinstance(alternatives, list):
            for option in alternatives:
                walk(option, f"{path}(anyOf)", object_depth)
        definitions = node.get("$defs", {})
        if isinstance(definitions, dict):
            for name, definition in definitions.items():
                walk(definition, f"{path}.$defs.{name}", 0)

    walk(schema, "$", 0)
    if property_count > MAX_PROPERTIES:
        problems.append(f"more than {MAX_PROPERTIES} properties in total")
    return problems


def parse_answer(text: str, source_count: int) -> dict:
    """Turn a model reply into an answer dict with FIELDS and "parsed". Never raise.

    - Valid JSON with exactly FIELDS and the right types: keep it, but drop citations
      outside 1..source_count and sort the rest. Strip a ```json fence first if there is one.
    - status "not_in_sources": answer must be NO_ANSWER, steps and citations empty.
    - Anything else: fall back to the plain text, citations from [n] markers,
      parsed=False. Empty text or text starting "I don't know" means not_in_sources.
    """
    plain = text.strip() if isinstance(text, str) else ""
    source_limit = source_count if type(source_count) is int and source_count > 0 else 0

    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", plain, re.IGNORECASE | re.DOTALL)
    json_text = fenced.group(1) if fenced else plain
    try:
        data = json.loads(json_text)
    except (ValueError, RecursionError):
        data = None

    if (
        isinstance(data, dict)
        and set(data) == set(FIELDS)
        and data["status"] in ("answered", "not_in_sources")
        and isinstance(data["answer"], str)
        and all(
            isinstance(data[field], list)
            and all(isinstance(item, str) for item in data[field])
            for field in ("steps", "safety_warnings")
        )
        and isinstance(data["citations"], list)
        and all(type(citation) is int for citation in data["citations"])
    ):
        answer = dict(data)
        answer["citations"] = sorted(
            {citation for citation in data["citations"] if 1 <= citation <= source_limit}
        )
        if answer["status"] == "not_in_sources":
            answer.update(answer=NO_ANSWER, steps=[], citations=[])
        answer["parsed"] = True
        return answer

    refused = not plain or plain.lower().startswith("i don't know")
    citations = set()
    for number in re.findall(r"\[(\d+)\]", plain):
        try:
            citation = int(number)
        except ValueError:
            continue
        if 1 <= citation <= source_limit:
            citations.add(citation)
    return {
        "status": "not_in_sources" if refused else "answered",
        "answer": NO_ANSWER if refused else plain,
        "steps": [],
        "safety_warnings": [],
        "citations": [] if refused else sorted(citations),
        "parsed": False,
    }
