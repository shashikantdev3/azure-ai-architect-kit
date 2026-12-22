from fastapi.testclient import TestClient

from app.main import create_app
from fernhollow.config import Settings
from fernhollow.models import NO_ANSWER


def _client(monkeypatch) -> TestClient:
    monkeypatch.setenv("LLM_PROVIDER", "stub")
    monkeypatch.setenv("SEARCH_PROVIDER", "memory")
    monkeypatch.setenv("MIN_RETRIEVAL_SCORE", "0.2")
    monkeypatch.setenv("DATA_DIR", "data/docs")
    return TestClient(create_app(Settings.from_env()))


def test_health(monkeypatch):
    with _client(monkeypatch) as client:
        body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["llm_provider"] == "stub"


def test_chat_returns_answer_with_citations(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/chat", json={"question": "Who must approve a part order of 8,000 EUR?"}
        )
    assert response.status_code == 200
    body = response.json()
    assert "site manager" in body["answer"]
    assert "parts-ordering.md" in [c["source"] for c in body["citations"]]


def test_chat_rejects_empty_question(monkeypatch):
    with _client(monkeypatch) as client:
        assert client.post("/api/chat", json={"question": ""}).status_code == 422


def test_chat_filters_document_and_refuses_missing_doc(monkeypatch):
    question = "What is the wind speed limit for climbing the tower?"
    with _client(monkeypatch) as client:
        found = client.post(
            "/api/chat", json={"question": question, "doc_id": "climbing-and-weather-limits"}
        )
        missing = client.post("/api/chat", json={"question": question, "doc_id": "not-a-document"})
        invalid = client.post("/api/chat", json={"question": question, "doc_id": ""})
    assert found.status_code == 200
    assert found.json()["citations"]
    assert {c["source"] for c in found.json()["citations"]} == {"climbing-and-weather-limits.md"}
    assert missing.json()["answer"] == NO_ANSWER
    assert missing.json()["citations"] == []
    assert invalid.status_code == 422


def test_chat_page_is_served(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "Fernhollow Assist" in response.text


def test_unknown_provider_fails_fast(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "nope")
    try:
        Settings.from_env()
    except ValueError as err:
        assert "LLM_PROVIDER" in str(err)
    else:
        raise AssertionError("expected ValueError")
