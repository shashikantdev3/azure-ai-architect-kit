"""Task 03.2: vector, keyword and hybrid search by hand.

Fill in the functions marked TODO. The page of the module explains cosine, and it has a test command
for each part. bm25_scores, rank, recall_at_k and vector_index_bytes are extra. This runs all tests:

  pytest modules/03-embeddings-and-vector-search/starter -x

The reference answer is in solution.py. Try first.
"""

from __future__ import annotations

import math  # noqa: F401  (you will need it)
from collections import Counter  # noqa: F401  (useful for bm25_scores)


def cosine(a: list[float], b: list[float]) -> float:
    """TODO: cosine similarity. Raise ValueError if one list has more numbers than the
    other. Return 0.0 if one of the lists has only zeros."""
    raise NotImplementedError


def normalize(vector: list[float]) -> list[float]:
    """TODO: scale the vector to length 1. Leave an all-zero vector as it is."""
    raise NotImplementedError


def exact_top_k(query: list[float], items: list[tuple[str, list[float]]], k: int) -> list[str]:
    """TODO: score every (id, vector) item with cosine and return the best k ids.
    Break ties on id so results are stable."""
    raise NotImplementedError


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """TODO: Reciprocal Rank Fusion. Each ranking adds 1 / (k + rank) to an id, rank from 1.
    Return (id, score) pairs from best to worst; break ties on id."""
    raise NotImplementedError


# ---- You can stop here. The rest is extra. ----


def bm25_scores(
    query_terms: list[str], docs: dict[str, list[str]], k1: float = 1.2, b: float = 0.75
) -> dict[str, float]:
    """TODO: BM25 score for every document that contains at least one query term.

    For each distinct query term in the document:
      idf  = ln((N - n + 0.5) / (n + 0.5) + 1)     N = number of docs, n = docs with the term
      part = idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc_len / avg_doc_len))
    Leave out documents whose score is 0.
    """
    raise NotImplementedError


def rank(scores: dict[str, float]) -> list[str]:
    """TODO: ids from best to worst score; break ties on id."""
    raise NotImplementedError


def recall_at_k(found: list[str], exact: list[str]) -> float:
    """TODO: share of the exact results that also appear in found. 1.0 when exact is empty."""
    raise NotImplementedError


def vector_index_bytes(
    documents: int,
    dimensions: int,
    bytes_per_value: int = 4,
    overhead: float = 0.0,
    deleted_ratio: float = 0.0,
) -> int:
    """TODO: raw = documents x dimensions x bytes_per_value;
    return round(raw x (1 + overhead) x (1 + deleted_ratio))."""
    raise NotImplementedError
