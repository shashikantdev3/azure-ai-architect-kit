"""The failure drill runs the real app against a broken network."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import failure_drill


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "stub")
    monkeypatch.setenv("SEARCH_PROVIDER", "memory")
    monkeypatch.setattr("fernhollow.retry.time.sleep", lambda seconds: None)


@pytest.mark.parametrize(
    ("name", "status", "calls"),
    [("healthy", 200, 3), ("model-busy", 429, 4), ("index-empty", 200, 2)],
)
def test_what_the_user_gets(name, status, calls):
    _, fault = failure_drill.scenarios()[name]
    got, text, _, count = failure_drill.run(fault)
    assert (got, count) == (status, calls)
    assert text


@pytest.mark.parametrize("name", ["model-down", "search-down"])
def test_these_two_never_look_like_a_good_answer(name):
    """Today they are a bare 500. Challenge C15.2 improves that, so only the minimum is tested."""
    _, fault = failure_drill.scenarios()[name]
    status, text, _, _ = failure_drill.run(fault)
    assert status >= 500 and text == failure_drill.PAGE_ERROR
    page = Path(failure_drill.__file__).parents[1] / "src" / "api" / "app" / "static" / "app.js"
    assert failure_drill.PAGE_ERROR in page.read_text("utf-8"), (
        "the drill shows what the page shows"
    )
