"""Tests for the evaluation metrics and release gates."""

import json
import math

import pytest

from fernhollow.evaluation import (
    GoldenItem,
    ItemResult,
    main,
    ndcg_at_k,
    percentile,
    precision_at_k,
    recall_at_k,
    score_item,
    summarise,
)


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


def test_retrieval_metrics_handle_rank_duplicates_and_missing_results():
    retrieved = ["other", "a", "a"]
    expected = ["a", "b", "b"]
    assert precision_at_k(retrieved, expected, 4) == 0.25
    assert recall_at_k(retrieved, expected, 4) == 0.5
    ideal = 1 + 1 / math.log2(3)
    assert ndcg_at_k(retrieved, expected, 4) == pytest.approx((1 / math.log2(3)) / ideal)
    assert precision_at_k([], expected, 4) == 0
    assert recall_at_k([], [], 4) == 1
    assert ndcg_at_k([], [], 4) == 1
    assert ndcg_at_k(["a", "b"], expected, 2) == 1
    assert recall_at_k(["other", "a"], expected, 1) == 0


@pytest.mark.parametrize("metric", [precision_at_k, recall_at_k, ndcg_at_k])
def test_retrieval_metrics_reject_nonpositive_k(metric):
    with pytest.raises(ValueError, match="k must be at least 1"):
        metric([], [], 0)


def test_score_and_summary_exclude_out_of_scope_from_retrieval_metrics(stub_service):
    item = GoldenItem(
        "wind",
        "What is the wind speed limit for climbing the tower?",
        ["climbing-and-weather-limits", "missing-document"],
    )
    result = score_item(item, stub_service)
    assert result.expected_docs == item.expected_docs
    assert result.recall == 0.5
    assert result.precision == 0.25
    assert 0 < result.ndcg < 1
    out_of_scope = _item("out_of_scope", 0, 0, 0)
    out_of_scope.recall = 1.0
    out_of_scope.ndcg = 1.0
    summary = summarise([result, out_of_scope])
    assert summary["recall_at_k"] == 0.5
    assert summary["precision_at_k"] == 0.25
    assert summary["ndcg_at_k"] == round(result.ndcg, 3)


def test_ndcg_gate_and_report_shape(monkeypatch, tmp_path, capsys, stub_service):
    monkeypatch.setattr("fernhollow.evaluation.build_service", lambda _: stub_service)
    monkeypatch.setattr("fernhollow.evaluation.ingest", lambda *args, **kwargs: None)
    golden = tmp_path / "golden.jsonl"
    golden.write_text(
        json.dumps(
            {
                "id": "q",
                "question": "What is the wind speed limit for climbing the tower?",
                "expected_docs": ["climbing-and-weather-limits", "not-present"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    out = tmp_path / "report.json"
    args = ["--golden", str(golden), "--out", str(out)]
    assert main([*args, "--min-ndcg", "0.5"]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["items"][0]["expected_docs"] == ["climbing-and-weather-limits", "not-present"]
    assert report["items"][0]["recall"] == 0.5
    assert 0 < report["items"][0]["ndcg"] < 1
    assert {"precision_at_k", "recall_at_k", "ndcg_at_k"} <= report["summary"].keys()
    assert main([*args, "--min-ndcg", "1"]) == 1
    assert "ndcg_at_k" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main([*args, "--min-ndcg", "1.1"])


def test_eval_ingestion_uses_chunk_settings(monkeypatch):
    from fernhollow import evaluation

    original_ingest = evaluation.ingest
    received = {}

    def capture(*args, **kwargs):
        received.update(kwargs)
        return original_ingest(*args, **kwargs)

    monkeypatch.setattr(evaluation, "ingest", capture)
    monkeypatch.setenv("LLM_PROVIDER", "stub")
    monkeypatch.setenv("SEARCH_PROVIDER", "memory")
    monkeypatch.setenv("CHUNK_MAX_CHARS", "400")
    monkeypatch.setenv("CHUNK_OVERLAP", "50")
    assert main([]) == 0
    assert received == {"chunk_max_chars": 400, "chunk_overlap": 50}


@pytest.mark.parametrize("bad", ['{"id": "h01" "question": "?"}', '{"id": "h01", "wrong": 1}', "5"])
def test_a_broken_question_file_names_the_line(tmp_path, capsys, bad):
    golden = tmp_path / "hard.jsonl"
    golden.write_text('{"id": "a", "question": "?", "expected_docs": []}\n\n' + bad + "\n")
    with pytest.raises(SystemExit) as stop:
        main(["--golden", str(golden)])
    assert stop.value.code == 2
    assert "hard.jsonl, line 3" in capsys.readouterr().err
