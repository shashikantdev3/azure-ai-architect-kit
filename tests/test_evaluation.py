"""Tests for the cost and speed numbers in the evaluation summary (module 01)."""

from fernhollow.evaluation import ItemResult, percentile, summarise


def _item(category: str, latency: int, prompt: int, completion: int) -> ItemResult:
    return ItemResult(
        id="x",
        category=category,
        retrieved_docs=[],
        hit=category == "answerable",
        reciprocal_rank=1.0,
        keyword_coverage=1.0,
        cited=True,
        refused=category == "out_of_scope",
        answer="",
        latency_ms=latency,
        prompt_tokens=prompt,
        completion_tokens=completion,
    )


def test_percentile_nearest_rank():
    assert percentile([], 95) == 0
    assert percentile([5], 95) == 5
    assert percentile(list(range(1, 21)), 95) == 19
    assert percentile(list(range(1, 21)), 50) == 10


def test_summary_reports_tokens_and_latency():
    summary = summarise([_item("answerable", 100, 1000, 100), _item("out_of_scope", 300, 0, 0)])
    assert summary["avg_prompt_tokens"] == 500
    assert summary["avg_completion_tokens"] == 50
    assert summary["avg_latency_ms"] == 200
    assert summary["p95_latency_ms"] == 300
    assert summary["hit_rate"] == 1.0
    assert summary["refusal_accuracy"] == 1.0
