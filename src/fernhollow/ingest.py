"""Load the Fernhollow documents, chunk them, embed them and push them to the index.

Run it:  python -m fernhollow.ingest --source data/docs
It reads the same environment variables as the API (see config.py).
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

from .chunking import DEFAULT_MAX_CHARS, DEFAULT_OVERLAP, chunk_document, load_folder
from .config import Settings
from .factory import build_models, build_retriever
from .models import Embedder
from .retrieval import Retriever


@dataclass
class IngestReport:
    documents: int
    chunks: int


def ingest(
    source: str,
    embedder: Embedder,
    retriever: Retriever,
    batch_size: int = 16,
    *,
    chunk_max_chars: int = DEFAULT_MAX_CHARS,
    chunk_overlap: int = DEFAULT_OVERLAP,
) -> IngestReport:
    documents = load_folder(source)
    chunks = [
        chunk
        for doc in documents
        for chunk in chunk_document(doc, max_chars=chunk_max_chars, overlap=chunk_overlap)
    ]
    retriever.ensure_index(embedder.dimensions)
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        retriever.upsert(batch, embedder.embed([c.text for c in batch]))
    return IngestReport(documents=len(documents), chunks=len(chunks))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Index the Fernhollow documents.")
    parser.add_argument("--source", default=None, help="Folder of Markdown files")
    args = parser.parse_args(argv)
    settings = Settings.from_env()
    _, embedder = build_models(settings)
    retriever = build_retriever(settings)
    report = ingest(
        args.source or settings.data_dir,
        embedder,
        retriever,
        chunk_max_chars=settings.chunk_max_chars,
        chunk_overlap=settings.chunk_overlap,
    )
    print(
        f"Indexed {report.documents} documents as {report.chunks} chunks "
        f"into '{settings.search_index}' ({settings.search_provider})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
