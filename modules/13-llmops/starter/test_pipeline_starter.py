"""Tests for Task 13.3.

  pytest modules/13-llmops/starter -x

It tests your starter file. CI sets STARTER_IMPL=solution to test solution.py.
"""

import importlib
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "pipeline_starter"
)

OLD = "repo:fernhollow/assist:environment:production"
NEW = "repo:fernhollow@111/assist@222:environment:production"


def test_the_two_forms_of_the_subject():
    assert impl.subject("fernhollow/assist", "production") == OLD
    assert impl.subject("fernhollow/assist", "production", 111, 222) == NEW


CREDENTIAL = {
    "issuer": "https://token.actions.githubusercontent.com",
    "subject": NEW,
    "audience": "api://AzureADTokenExchange",
}
TOKEN = {"iss": CREDENTIAL["issuer"], "sub": NEW, "aud": CREDENTIAL["audience"]}


def test_a_matching_job_is_trusted():
    assert impl.trusts(CREDENTIAL, TOKEN) is True


@pytest.mark.parametrize(
    "change",
    [
        {"sub": OLD},
        {"sub": NEW.replace("production", "Production")},
        {"sub": "repo:fernhollow@111/assist@222:pull_request"},
        {"iss": "https://example.com"},
        {"aud": "api://something-else"},
        {"sub": None},
    ],
    ids=["old-form", "upper-case", "pull-request", "other-issuer", "other-audience", "missing"],
)
def test_almost_right_is_not_trusted(change):
    assert impl.trusts(CREDENTIAL, TOKEN | change) is False


def test_missing_on_both_sides_is_not_a_match():
    assert impl.trusts({}, {}) is False


@pytest.mark.parametrize(
    ("now", "requests", "errors", "then"),
    [
        (0, 0, 0, 10),
        (10, 99, 0, 10),  # not enough to judge
        (10, 100, 1, 50),
        (50, 1000, 15, 100),  # 1.5% against 1%: inside the margin
        (50, 1000, 30, 0),  # 3% against 1%: go back
        (100, 1000, 0, 100),
        (100, 1000, 100, 0),
    ],
)
def test_the_rollout(now, requests, errors, then):
    assert impl.next_step(now, requests, errors, old_error_rate=0.01) == then
