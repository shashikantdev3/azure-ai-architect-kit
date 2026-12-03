from __future__ import annotations

from pathlib import Path

import pytest

from fernhollow.ingest import ingest
from fernhollow.models import HashEmbedder, StubChat
from fernhollow.rag import RagService
from fernhollow.retrieval import InMemoryRetriever

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "docs"


@pytest.fixture
def stub_service() -> RagService:
    embedder = HashEmbedder(256)
    retriever = InMemoryRetriever()
    ingest(str(DATA), embedder, retriever)
    return RagService(StubChat(), embedder, retriever, top_k=4, min_score=0.2)
