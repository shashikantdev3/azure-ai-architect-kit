"""Reference answer for Task 03.2: vector, keyword and hybrid search by hand.

Try vector_search_starter.py first. These functions are small on purpose: Azure AI Search,
Qdrant and Cosmos DB do the same things at scale, with faster (approximate) algorithms.
"""

from __future__ import annotations

import math
from collections import Counter


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity: 1 means same direction, 0 unrelated, -1 opposite."""
    if len(a) != len(b):
        raise ValueError("vectors must have the same number of dimensions")
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def normalize(vector: list[float]) -> list[float]:
    """Scale to length 1. For unit vectors, dot product equals cosine similarity."""
    norm = math.sqrt(sum(x * x for x in vector))
    if norm == 0:
        return list(vector)
    return [x / norm for x in vector]


def exact_top_k(query: list[float], items: list[tuple[str, list[float]]], k: int) -> list[str]:
    """Exhaustive k nearest neighbours: score every item. Ties break on id, for stable tests."""
    scored = sorted(items, key=lambda item: (-cosine(query, item[1]), item[0]))
    return [item_id for item_id, _ in scored[:k]]


def bm25_scores(
    query_terms: list[str], docs: dict[str, list[str]], k1: float = 1.2, b: float = 0.75
) -> dict[str, float]:
    """Okapi BM25 keyword scores for every document that contains at least one query term.

    docs maps a document id to its list of terms (already tokenized).
    idf = ln((N - n + 0.5) / (n + 0.5) + 1), where n is how many documents contain the term.
    """
    if not docs:
        return {}
    n_docs = len(docs)
    avg_len = sum(len(terms) for terms in docs.values()) / n_docs or 1.0
    doc_freq: Counter[str] = Counter()
    for terms in docs.values():
        doc_freq.update(set(terms))
    scores: dict[str, float] = {}
    for doc_id, terms in docs.items():
        counts = Counter(terms)
        score = 0.0
        for term in set(query_terms):
            tf = counts.get(term, 0)
            if tf == 0:
                continue
            n = doc_freq[term]
            idf = math.log((n_docs - n + 0.5) / (n + 0.5) + 1)
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(terms) / avg_len))
        if score > 0:
            scores[doc_id] = score
    return scores


def rank(scores: dict[str, float]) -> list[str]:
    """Ids from best to worst score. Ties break on id."""
    return [doc_id for doc_id, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal Rank Fusion: each list adds 1 / (k + rank) to an id, rank starting at 1.

    Returns (id, score) from best to worst. Ties break on id.
    """
    fused: dict[str, float] = {}
    for ranking in rankings:
        for position, doc_id in enumerate(ranking, start=1):
            fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (k + position)
    return sorted(fused.items(), key=lambda kv: (-kv[1], kv[0]))


def recall_at_k(found: list[str], exact: list[str]) -> float:
    """Share of the exact top-k results that an approximate search also found."""
    if not exact:
        return 1.0
    return len(set(found) & set(exact)) / len(set(exact))


def vector_index_bytes(
    documents: int,
    dimensions: int,
    bytes_per_value: int = 4,
    overhead: float = 0.0,
    deleted_ratio: float = 0.0,
) -> int:
    """Estimated in-memory size of one vector field, using the method on Learn.

    raw = documents x dimensions x bytes per value (4 for float32, 2 for float16, 1 for int8).
    estimate = raw x (1 + algorithm overhead) x (1 + share of deleted documents not yet cleaned).
    """
    raw = documents * dimensions * bytes_per_value
    return round(raw * (1 + overhead) * (1 + deleted_ratio))
