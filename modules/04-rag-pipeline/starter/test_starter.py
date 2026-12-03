"""Tests for Task 04.2.

  pytest modules/04-rag-pipeline/starter -q                       # tests your rag_starter.py
  STARTER_IMPL=solution pytest modules/04-rag-pipeline/starter -q # tests solution.py (CI)
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "rag_starter"
)

DOC = """# Gearbox Oil Change

Intro line.

## When to change

Change the oil every 30 months.

## Steps

Step one is long. """ + ("word " * 60) + """

Step two is also long. """ + ("word " * 60) + """

## Empty section
"""


def test_chunks_follow_headings():
    chunks = impl.chunk_markdown(DOC, max_chars=400)
    sections = [c["section"] for c in chunks]
    assert sections[0] == "Gearbox Oil Change"
    assert "When to change" in sections
    assert "Empty section" not in sections


def test_chunk_text_includes_heading():
    chunks = impl.chunk_markdown(DOC, max_chars=400)
    when = next(c for c in chunks if c["section"] == "When to change")
    assert when["text"].startswith("When to change")
    assert "30 months" in when["text"]


def test_long_sections_are_split():
    chunks = impl.chunk_markdown(DOC, max_chars=400)
    steps = [c for c in chunks if c["section"] == "Steps"]
    assert len(steps) == 2


def test_top_k_orders_by_similarity():
    items = [({"id": "a"}, [1.0, 0.0]), ({"id": "b"}, [0.0, 1.0]), ({"id": "c"}, [0.7, 0.7])]
    result = impl.top_k([1.0, 0.1], items, k=2)
    assert [c["id"] for c in result] == ["a", "c"]
    assert result[0]["score"] >= result[1]["score"]


def test_prompt_has_rules_numbered_sources_and_question():
    messages = impl.build_prompt("How often?", [{"text": "Every 30 months."}, {"text": "Other."}])
    assert messages[0]["role"] == "system"
    assert "don't know" in messages[0]["content"].lower()
    user = messages[-1]["content"]
    assert "[1] Every 30 months." in user and "[2] Other." in user
    assert user.strip().endswith("How often?")


@pytest.mark.parametrize("fn", ["chunk_markdown", "top_k", "build_prompt"])
def test_functions_exist(fn):
    assert callable(getattr(impl, fn))
