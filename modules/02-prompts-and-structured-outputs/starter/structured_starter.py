"""Task 02.3: a structured answer the code can trust, and a safe way to read it.

Fill in the functions marked TODO. The page of the module has a test command for each part.
schema_problems is extra. This runs all tests, also the ones for schema_problems:

  pytest modules/02-prompts-and-structured-outputs/starter -x

The reference answer is in solution.py. Try first.
Rules for strict schemas on Azure:
https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs
"""

from __future__ import annotations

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
    """TODO: a JSON schema (an object) with exactly these fields, all required:

    status          string, enum "answered" or "not_in_sources"
    answer          string
    steps           array of strings
    safety_warnings array of strings
    citations       array of integers

    Remember additionalProperties: false. Descriptions help the model.
    """
    raise NotImplementedError


def response_format(schema: dict, name: str = "fernhollow_answer") -> dict:
    """TODO: the Chat Completions response_format for strict structured output:
    {"type": "json_schema", "json_schema": {"name": ..., "strict": True, "schema": ...}}
    """
    raise NotImplementedError


def schema_problems(schema: dict) -> list[str]:
    """TODO: return a list of problems that would make Azure reject the schema.

    Check: unsupported keywords anywhere; every object has additionalProperties false and
    lists all its properties in required; objects nested at most MAX_DEPTH levels; at most
    MAX_PROPERTIES properties in total; the root is not anyOf. Empty list = fine.
    Name the field and the rule in each problem, for example "$.a: 'pattern' is not supported"
    or "$.n: nested deeper than 5 levels".
    """
    raise NotImplementedError


def parse_answer(text: str, source_count: int) -> dict:
    """TODO: turn a model reply into a dict with FIELDS plus "parsed" (bool). Never raise.

    - Valid JSON with exactly FIELDS and the right types: keep it, but drop citations
      outside 1..source_count and sort the rest. Strip a ```json fence first if there is one.
    - status "not_in_sources": answer must be NO_ANSWER, steps and citations empty.
    - Anything else: fall back to the plain text, citations from [n] markers,
      parsed=False. Empty text or text starting "I don't know" means not_in_sources.
    """
    raise NotImplementedError
