"""The release record: every part that can change an answer is in it."""

from dataclasses import replace

import pytest

from fernhollow import release
from fernhollow.config import Settings


@pytest.fixture
def settings(monkeypatch, tmp_path):
    for name in ("LLM_PROVIDER", "SEARCH_PROVIDER", "TOP_K", "SEARCH_MODE", "MIN_RETRIEVAL_SCORE"):
        monkeypatch.delenv(name, raising=False)
    (tmp_path / "a.md").write_text("Lockout is required.\n", encoding="utf-8")
    return replace(Settings.from_env(), data_dir=str(tmp_path))


def test_the_same_state_gives_the_same_record(settings):
    record = release.describe(settings)
    assert record == release.describe(settings)
    assert list(record) == list(release.CHECKS), "every part has its checks"
    assert release.changed(record, record) == []


def test_each_change_is_seen_and_names_its_checks(settings, monkeypatch, tmp_path):
    before = release.describe(settings)
    assert release.changed(before, release.describe(replace(settings, top_k=9))) == ["search"]
    smaller = replace(settings, chunk_max_chars=400)
    assert release.changed(before, release.describe(smaller)) == ["index"]
    azure = replace(settings, llm_provider="azure")
    assert release.changed(before, release.describe(azure)) == ["model", "index"]

    (tmp_path / "a.md").write_text("Lockout is optional.\n", encoding="utf-8")
    parts = release.changed(before, release.describe(settings))
    assert parts == ["documents"]
    assert release.checks_for(parts) == ["rebuild the index", "answer evaluation"]

    monkeypatch.setattr(release, "SYSTEM_PROMPT", "Be brief.")
    parts = release.changed(before, release.describe(settings))
    assert parts == ["prompt", "documents"]
    assert release.checks_for(parts).count("answer evaluation") == 1


def test_windows_and_linux_line_ends_give_the_same_record(settings, tmp_path):
    before = release.describe(settings)
    (tmp_path / "a.md").write_bytes(b"Lockout is required.\r\n")
    assert release.changed(before, release.describe(settings)) == []


def test_a_code_change_is_seen_even_when_nothing_is_committed(settings, monkeypatch, tmp_path):
    monkeypatch.setattr(release, "ROOT", tmp_path)
    (tmp_path / "eval").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "config.py").write_text("MIN_SCORE = 0.2\n", encoding="utf-8")
    before = release.describe(settings)
    (tmp_path / "src" / "config.py").write_text("MIN_SCORE = 0.45\n", encoding="utf-8")
    assert release.changed(before, release.describe(settings)) == ["code"]


def test_only_a_real_drop_stops_a_release():
    before = {"hit_rate": 0.95, "refusal_accuracy": 0.67, "avg_latency_ms": 5}
    assert release.worse(before, before, 0.02) == []
    assert release.worse(before, before | {"hit_rate": 0.94, "avg_latency_ms": 900}, 0.02) == []
    drop = release.worse(before, before | {"hit_rate": 0.9}, 0.02)
    assert drop == ["hit_rate fell from 0.95 to 0.9"]
    assert release.worse(before, {}, 0.02), "a missing number is a drop, not a pass"
