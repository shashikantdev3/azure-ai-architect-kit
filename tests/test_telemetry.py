"""Telemetry start-up order and local traces. The trace tests need opentelemetry-sdk (CI has it)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_nothing_happens_without_a_connection_string(monkeypatch):
    from fernhollow import telemetry

    monkeypatch.delenv("APPLICATIONINSIGHTS_CONNECTION_STRING", raising=False)
    assert telemetry.configure() is False


def test_telemetry_is_ready_before_fastapi_is_imported(tmp_path):
    """An app class that is imported too early is never traced, and nothing reports an error."""
    package = tmp_path / "azure" / "monitor"
    package.mkdir(parents=True)
    (package / "opentelemetry.py").write_text(
        "import sys\n"
        "def configure_azure_monitor(**options):\n"
        "    print('fastapi loaded:', 'fastapi' in sys.modules, options)\n",
        encoding="utf-8",
    )
    code = (
        "import sys; sys.modules.pop('azure', None)\n"
        "import azure; azure.__path__ = [sys.argv[1]]\n"
        "import app.main; print('app ready:', app.main.app.title != '')\n"
    )
    paths = [str(tmp_path), str(ROOT / "src"), str(ROOT / "src" / "api")]
    env = os.environ | {
        "PYTHONPATH": os.pathsep.join(paths),
        "APPLICATIONINSIGHTS_CONNECTION_STRING": "InstrumentationKey=test",
        "LLM_PROVIDER": "stub",
        "SEARCH_PROVIDER": "memory",
    }
    command = [sys.executable, "-c", code, str(tmp_path / "azure")]
    result = subprocess.run(command, env=env, capture_output=True, text=True, cwd=ROOT, timeout=100)
    assert result.returncode == 0, result.stderr
    first, last = result.stdout.splitlines()
    assert first == "fastapi loaded: False {'logger_name': 'fernhollow'}"
    assert last == "app ready: True"


@pytest.fixture
def telemetry():
    pytest.importorskip("opentelemetry.sdk")
    from fernhollow import telemetry

    return telemetry


def test_one_question_gives_one_tree(telemetry, stub_service):
    service = telemetry.trace_service(stub_service)
    with telemetry.record("answer") as traces:
        answer = service.answer("What is the wind speed limit for climbing the tower?")
    assert len(traces) == 1
    steps = traces[0].children
    assert [step.name for step in steps] == ["embed question", "search index", "write answer"]
    assert steps[1].details == {"hits": 4}
    assert steps[2].details == {"model": answer.model}


def test_no_step_after_the_search_when_nothing_was_found(telemetry, stub_service):
    service = telemetry.trace_service(stub_service)
    service.min_score = 0.99
    with telemetry.record("answer") as traces:
        service.answer("What is the wind speed limit for climbing the tower?")
    assert [step.name for step in traces[0].children] == ["embed question", "search index"]


def test_the_trace_holds_no_text_of_the_user_or_the_model(telemetry, stub_service):
    service = telemetry.trace_service(stub_service)
    with telemetry.record("answer") as traces:
        answer = service.answer("What is the wind speed limit? My badge number is 4711.")
    printed = "\n".join(traces[0].lines())
    assert "4711" not in printed
    assert answer.text[:30] not in printed


def test_a_failed_step_is_marked(telemetry, stub_service):
    def broken(*_args, **_kwargs):
        raise TimeoutError("search is down")

    stub_service.retriever.search = broken
    service = telemetry.trace_service(stub_service)
    with pytest.raises(TimeoutError), telemetry.record("answer") as traces:
        service.answer("What is the wind speed limit for climbing the tower?")
    failed = traces[0].children[-1]
    assert failed.name == "search index"
    assert "search is down" in failed.error
    assert "ERROR" in "\n".join(traces[0].lines())
