import pytest

from fernhollow.chunking import Document, chunk_document, load_folder, slug
from fernhollow.config import Settings
from fernhollow.ingest import ingest
from fernhollow.models import HashEmbedder
from fernhollow.retrieval import InMemoryRetriever
from tests.conftest import DATA


def test_slug():
    assert slug("Lockout Tagout_v2") == "lockout-tagout-v2"


def test_chunks_follow_headings():
    doc = Document("d", "T", "d.md", "# T\nintro\n## A\nalpha text\n## B\nbeta text")
    chunks = chunk_document(doc)
    assert [c.section for c in chunks] == ["T", "A", "B"]
    assert chunks[1].text.startswith("A\nalpha")
    assert chunks[0].id == "d-000"


def test_long_sections_are_split_with_overlap():
    body = "\n\n".join(f"Paragraph {i} " + "word " * 60 for i in range(10))
    doc = Document("d", "T", "d.md", f"## Long\n{body}")
    chunks = chunk_document(doc, max_chars=800, overlap=100)
    assert len(chunks) > 1
    assert all(len(c.text) <= 800 + 100 + 400 for c in chunks)
    assert len({c.id for c in chunks}) == len(chunks)


def test_sample_data_loads():
    docs = load_folder(DATA)
    assert len(docs) >= 9
    assert all(d.title and d.text for d in docs)
    ids = [c.id for d in docs for c in chunk_document(d)]
    assert len(ids) == len(set(ids)), "chunk ids must be unique across documents"


def test_chunk_settings_and_ingestion(monkeypatch, tmp_path):
    monkeypatch.setenv("CHUNK_MAX_CHARS", "30")
    monkeypatch.setenv("CHUNK_OVERLAP", "5")
    settings = Settings.from_env()
    (tmp_path / "example.md").write_text(
        "## Section\n" + "\n\n".join(["a" * 20, "b" * 20, "c" * 20]),
        encoding="utf-8",
    )
    retriever = InMemoryRetriever()
    report = ingest(
        str(tmp_path),
        HashEmbedder(16),
        retriever,
        chunk_max_chars=settings.chunk_max_chars,
        chunk_overlap=settings.chunk_overlap,
    )
    assert report.chunks == retriever.count() == 3
    hits = retriever.search("", [0.0] * 16, 3)
    assert hits[1].chunk.text == "Section\n" + "a" * 5 + "\n\n" + "b" * 20


def test_chunk_setting_defaults(monkeypatch):
    monkeypatch.delenv("CHUNK_MAX_CHARS", raising=False)
    monkeypatch.delenv("CHUNK_OVERLAP", raising=False)
    settings = Settings.from_env()
    assert (settings.chunk_max_chars, settings.chunk_overlap) == (1200, 150)


@pytest.mark.parametrize(("size", "overlap"), [("0", "0"), ("100", "-1"), ("100", "100")])
def test_invalid_chunk_settings_are_rejected(monkeypatch, size, overlap):
    monkeypatch.setenv("CHUNK_MAX_CHARS", size)
    monkeypatch.setenv("CHUNK_OVERLAP", overlap)
    with pytest.raises(ValueError, match="CHUNK_MAX_CHARS"):
        Settings.from_env()
