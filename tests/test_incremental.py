"""Incremental updates: the index is equal to the source after every run."""

import json

import httpx
import pytest

from fernhollow.incremental import Ledger, delete_chunks, sync
from fernhollow.models import HashEmbedder
from fernhollow.retrieval import AzureSearchRetriever, InMemoryRetriever, QdrantRetriever
from fernhollow.retry import RetryPolicy

LONG = "# Crane\n\n## Approval\n\nThe site manager approves.\n\n## Desk\n\nExtension 210.\n"
SHORT = "# Crane\n\n## Approval\n\nThe safety lead approves.\n"


class CountingEmbedder(HashEmbedder):
    texts = 0

    def embed(self, texts):
        self.texts += len(texts)
        return super().embed(texts)


@pytest.fixture
def world(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    for name, text in {
        "crane": LONG,
        "oil": "# Oil\n\nChange it.\n",
        "fire": "# Fire\n\nOut!\n",
    }.items():
        (docs / f"{name}.md").write_text(text, encoding="utf-8")
    embedder, index = CountingEmbedder(), InMemoryRetriever()
    path = tmp_path / "ledger.json"

    def run(recipe="v1", **options):
        """Each run reads the ledger again, like a new process."""
        return sync(docs, embedder, index, Ledger(path, recipe), **options)

    return docs, embedder, index, run


def texts(index):
    return " ".join(chunk.text for chunk, _ in index._items)


def test_the_first_run_loads_everything_and_the_second_nothing(world):
    _, embedder, index, run = world
    plan, embedded = run()
    assert (len(plan.new), embedded, index.count()) == (3, 4, 4)
    plan, embedded = run()
    assert (plan.unchanged, embedded, embedder.texts) == (3, 0, 4)


def test_a_shorter_document_leaves_nothing_behind(world):
    docs, embedder, index, run = world
    run()
    (docs / "crane.md").write_text(SHORT, encoding="utf-8")
    plan, embedded = run()
    assert ([d.doc_id for d in plan.changed], embedded) == (["crane"], 1)
    assert "safety lead" in texts(index)
    assert "site manager" not in texts(index)
    assert "Extension 210" not in texts(index)


def test_a_deleted_document_is_gone(world):
    docs, _, index, run = world
    run()
    (docs / "crane.md").unlink()
    plan, _ = run()
    assert plan.deleted == ["crane"]
    assert "crane" not in texts(index).lower() and index.count() == 2


def test_another_recipe_embeds_everything_again(world):
    _, _, index, run = world
    run()
    plan, embedded = run(recipe="v2")
    assert (len(plan.changed), embedded, index.count()) == (3, 4, 4)


def test_the_chunk_size_is_used_and_bigger_chunks_leave_no_old_pieces(world):
    docs, _, index, run = world
    (docs / "oil.md").write_text("# Oil\n\nDrain it.\n\nFill it.\n\nCheck it.\n", "utf-8")
    run(recipe="small", chunk_max_chars=12, chunk_overlap=0)
    small = index.count()
    run(recipe="big")
    assert small > index.count() == 4


def test_a_deleted_index_is_filled_again(world):
    _, _, index, run = world
    run()
    index._items = []  # azd down, then azd up
    plan, embedded = run()
    assert (len(plan.new), embedded, index.count()) == (3, 4, 4)


def test_an_empty_folder_does_not_empty_the_index(world):
    docs, _, index, run = world
    run()
    for file in docs.glob("*.md"):
        file.unlink()
    with pytest.raises(RuntimeError, match="Nothing was changed"):
        run()
    assert index.count() == 4
    run(allow_mass_delete=True)
    assert index.count() == 0


def test_a_crash_in_the_middle_is_repaired_by_the_next_run(world, monkeypatch):
    _, embedder, index, run = world
    good, calls = embedder.embed, []

    def breaks_on_second_call(batch):
        calls.append(batch)
        if len(calls) == 2:
            raise ConnectionError("the network is gone")
        return good(batch)

    monkeypatch.setattr(embedder, "embed", breaks_on_second_call)
    with pytest.raises(ConnectionError):
        run()
    plan, _ = run()
    assert (plan.unchanged, len(plan.new), index.count()) == (1, 2, 4)


def test_delete_requests_of_the_real_stores():
    seen = []

    def handler(request):
        seen.append((request.method, request.url.path, json.loads(request.content)))
        return httpx.Response(200, json={})

    http, policy = httpx.Client(transport=httpx.MockTransport(handler)), RetryPolicy(max_retries=0)
    azure = AzureSearchRetriever("https://s", "docs", lambda: "t", http=http, retry_policy=policy)
    delete_chunks(azure, ["a-000"])
    delete_chunks(QdrantRetriever("http://q", "docs", http, policy), ["a-000"])
    delete_chunks(azure, [])
    assert seen[0] == (
        "POST",
        "/indexes/docs/docs/index",
        {"value": [{"@search.action": "delete", "id": "a-000"}]},
    )
    assert seen[1][1] == "/collections/docs/points/delete"
    assert seen[1][2]["filter"]["must"][0]["match"] == {"any": ["a-000"]}
    assert len(seen) == 2
