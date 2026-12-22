"""The REST clients are tested with a fake HTTP transport: no network, no Azure."""

import json

import httpx
import pytest

from fernhollow.chunking import Chunk
from fernhollow.models import ModelError, OpenAICompatibleClient
from fernhollow.retrieval import AzureSearchRetriever, InMemoryRetriever, QdrantRetriever


def _client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_chat_sends_bearer_token_and_parses_reply():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("Authorization")
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={"model": "chat", "choices": [{"message": {"content": "Hi [1]"}}], "usage": {}},
        )

    client = OpenAICompatibleClient(
        "https://x.openai.azure.com/openai/v1",
        "chat",
        "embedding",
        1536,
        token_provider=lambda: "token123",
        http=_client(handler),
    )
    result = client.complete([{"role": "user", "content": "hello"}])
    assert result.text == "Hi [1]"
    assert seen["url"] == "https://x.openai.azure.com/openai/v1/chat/completions"
    assert seen["auth"] == "Bearer token123"
    assert seen["body"]["model"] == "chat"
    assert "temperature" not in seen["body"]


def test_local_client_sends_no_auth_and_orders_embeddings():
    def handler(request: httpx.Request) -> httpx.Response:
        assert "Authorization" not in request.headers
        return httpx.Response(
            200, json={"data": [{"index": 1, "embedding": [2.0]}, {"index": 0, "embedding": [1.0]}]}
        )

    client = OpenAICompatibleClient(
        "http://localhost:11434/v1", "llama", "nomic", 1, http=_client(handler)
    )
    assert client.embed(["a", "b"]) == [[1.0], [2.0]]


def test_model_errors_keep_the_status_code():
    client = OpenAICompatibleClient(
        "http://x/v1", "m", "e", 1, http=_client(lambda r: httpx.Response(429, text="slow down"))
    )
    with pytest.raises(ModelError) as err:
        client.complete([{"role": "user", "content": "hi"}])
    assert err.value.status_code == 429


def test_azure_search_hybrid_body_and_parsing():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer t"
        assert "api-version=2024-07-01" in str(request.url)
        body = json.loads(request.content)
        assert body["search"] == "oil change"
        assert body["vectorQueries"][0]["fields"] == "text_vector"
        return httpx.Response(
            200,
            json={
                "value": [
                    {
                        "@search.score": 0.03,
                        "id": "a-000",
                        "doc_id": "a",
                        "title": "A",
                        "source": "a.md",
                        "section": "S",
                        "text": "t",
                    }
                ]
            },
        )

    retriever = AzureSearchRetriever(
        "https://s.search.windows.net", "idx", lambda: "t", http=_client(handler)
    )
    hits = retriever.search("oil change", [0.1, 0.2], 3)
    assert hits[0].chunk.doc_id == "a"
    assert hits[0].score == pytest.approx(0.03)


def test_azure_search_vector_mode_has_no_text_query():
    retriever = AzureSearchRetriever("https://s", "idx", lambda: "t", mode="vector")
    body = retriever.search_body("q", [0.1], 2)
    assert "search" not in body and body["vectorQueries"]


def test_azure_search_index_definition_uses_dimensions():
    retriever = AzureSearchRetriever("https://s", "idx", lambda: "t")
    fields = {f["name"]: f for f in retriever.index_definition(768)["fields"]}
    assert fields["text_vector"]["dimensions"] == 768
    assert fields["id"]["key"] is True


def test_qdrant_upsert_uses_stable_uuids():
    bodies = []

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"result": {}})

    retriever = QdrantRetriever("http://q:6333", "c", http=_client(handler))
    chunk = Chunk("a-000", "a", "A", "a.md", "", "t")
    retriever.upsert([chunk], [[0.1]])
    retriever.upsert([chunk], [[0.1]])
    assert bodies[0]["points"][0]["id"] == bodies[1]["points"][0]["id"]


def test_memory_filter_applies_before_top_k():
    retriever = InMemoryRetriever()
    chunks = [
        Chunk("a-0", "a", "A", "a.md", "", "a"),
        Chunk("b-0", "b", "B", "b.md", "", "b"),
    ]
    retriever.upsert(chunks, [[1.0, 0.0], [0.0, 1.0]])
    assert [h.chunk.doc_id for h in retriever.search("q", [1.0, 0.0], 1)] == ["a"]
    assert [h.chunk.doc_id for h in retriever.search("q", [1.0, 0.0], 1, doc_id="b")] == ["b"]
    assert retriever.search("q", [1.0, 0.0], 1, doc_id="missing") == []


def test_qdrant_filter_is_sent_to_server():
    chunks = [
        Chunk("a-0", "a", "A", "a.md", "", "a"),
        Chunk("b-0", "b", "B", "b.md", "", "b"),
    ]

    def handler(request):
        body = json.loads(request.content)
        assert body["filter"] == {"must": [{"key": "doc_id", "match": {"value": "b"}}]}
        return httpx.Response(
            200,
            json={
                "result": [
                    {"payload": vars(chunk), "score": 1.0}
                    for chunk in chunks
                    if chunk.doc_id == body["filter"]["must"][0]["match"]["value"]
                ]
            },
        )

    retriever = QdrantRetriever("http://q", "idx", http=_client(handler))
    assert [h.chunk.doc_id for h in retriever.search("q", [1.0], 1, doc_id="b")] == ["b"]


@pytest.mark.parametrize("mode", ["hybrid", "vector", "keyword"])
def test_azure_search_filter_escapes_values_and_prefilters_vectors(mode):
    requested_id = "b' or doc_id eq 'a"

    def handler(request):
        body = json.loads(request.content)
        assert body["filter"] == "doc_id eq 'b'' or doc_id eq ''a'"
        if mode == "keyword":
            assert "vectorFilterMode" not in body
        else:
            assert body["vectorFilterMode"] == "preFilter"
        return httpx.Response(
            200,
            json={"value": [{"id": "b-0", "doc_id": requested_id, "@search.score": 1.0}]},
        )

    retriever = AzureSearchRetriever(
        "https://s", "idx", lambda: "t", mode=mode, http=_client(handler)
    )
    assert [h.chunk.doc_id for h in retriever.search("q", [1.0], 1, doc_id=requested_id)] == [
        requested_id
    ]
    assert "filter" not in retriever.search_body("q", [1.0], 1)


def test_chat_sends_response_format_only_when_asked():
    bodies = []

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}]})

    client = OpenAICompatibleClient(
        "http://localhost:11434/v1", "llama", "nomic", 1, http=_client(handler)
    )
    schema = {"type": "json_schema", "json_schema": {"name": "a", "strict": True, "schema": {}}}
    client.complete([{"role": "user", "content": "hi"}])
    client.complete([{"role": "user", "content": "hi"}], response_format=schema)
    assert "response_format" not in bodies[0]
    assert bodies[1]["response_format"] == schema
