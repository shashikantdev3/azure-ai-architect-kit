from fernhollow.chunking import Document, chunk_document, load_folder, slug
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
