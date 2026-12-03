"""Tests for Task 03.2.

  pytest modules/03-embeddings-and-vector-search/starter -q                        # starter
  STARTER_IMPL=solution pytest modules/03-embeddings-and-vector-search/starter -q  # CI
"""

import importlib
import math
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "vector_search_starter"
)


def test_cosine_basics():
    assert impl.cosine([1, 0], [1, 0]) == pytest.approx(1.0)
    assert impl.cosine([1, 0], [0, 1]) == pytest.approx(0.0)
    assert impl.cosine([1, 0], [-1, 0]) == pytest.approx(-1.0)
    assert impl.cosine([3, 4], [6, 8]) == pytest.approx(1.0)  # length does not matter
    assert impl.cosine([0, 0], [1, 1]) == 0.0


def test_cosine_rejects_mixed_dimensions():
    with pytest.raises(ValueError):
        impl.cosine([1, 0, 0], [1, 0])


def test_normalize_gives_unit_length_and_dot_equals_cosine():
    a, b = impl.normalize([3, 4]), impl.normalize([1, 2])
    assert math.sqrt(sum(x * x for x in a)) == pytest.approx(1.0)
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    assert dot == pytest.approx(impl.cosine([3, 4], [1, 2]))
    assert impl.normalize([0, 0]) == [0, 0]


def test_exact_top_k_orders_by_similarity_with_stable_ties():
    items = [("c", [0, 1]), ("a", [1, 0]), ("b", [1, 0]), ("d", [1, 1])]
    assert impl.exact_top_k([1, 0], items, 3) == ["a", "b", "d"]


def test_bm25_rewards_rare_terms_and_skips_misses():
    docs = {
        "yaw": ["yaw", "fault", "y-310", "check", "encoder"],
        "oil": ["gearbox", "oil", "change", "check"],
        "loto": ["lock", "rotor", "check"],
    }
    scores = impl.bm25_scores(["y-310", "check"], docs)
    assert set(scores) == {"yaw", "oil", "loto"}
    assert impl.rank(scores)[0] == "yaw"
    assert scores["yaw"] > scores["oil"]
    assert impl.bm25_scores(["blade"], docs) == {}


def test_bm25_prefers_shorter_document_for_same_match():
    docs = {"short": ["oil", "x"], "long": ["oil"] + ["x"] * 20}
    scores = impl.bm25_scores(["oil"], docs)
    assert scores["short"] > scores["long"]


def test_rrf_matches_the_formula_and_rewards_agreement():
    fused = dict(impl.rrf([["a", "b"], ["b", "c"]], k=60))
    assert fused["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert fused["a"] == pytest.approx(1 / 61)
    assert impl.rrf([["a", "b"], ["b", "c"]])[0][0] == "b"


def test_rrf_scores_are_small_and_tie_breaks_on_id():
    fused = impl.rrf([["x"], ["y"]])
    assert [doc_id for doc_id, _ in fused] == ["x", "y"]
    assert all(score <= 2 / 61 for _, score in fused)


def test_recall_at_k():
    assert impl.recall_at_k(["a", "b", "x"], ["a", "b", "c"]) == pytest.approx(2 / 3)
    assert impl.recall_at_k([], []) == 1.0


def test_vector_index_bytes_matches_learn_example():
    # Learn: 1,000 documents x 1,536 float32 dimensions = 6,144,000 bytes before overhead.
    assert impl.vector_index_bytes(1000, 1536) == 6_144_000
    assert impl.vector_index_bytes(1000, 1536, overhead=0.01) == 6_205_440
    assert impl.vector_index_bytes(1000, 1536, bytes_per_value=1) == 1_536_000
    assert impl.vector_index_bytes(1000, 1536, deleted_ratio=0.1) == 6_758_400
