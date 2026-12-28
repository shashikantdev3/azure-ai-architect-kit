# Evaluation

The golden set and results for Fernhollow Assist. Code: `src/fernhollow/evaluation.py`.

## The golden set

[golden.jsonl](golden.jsonl) has 37 synthetic questions:

- 31 **answerable**, each with the document or documents that should be found (`expected_docs`) and words the answer must contain (`must_include`).
- 6 **out of scope**, including unsupported models and real-time data, which must get "I don't know".

## Metrics

| Metric | Question it answers |
|---|---|
| `hit_rate` | Did retrieval find an expected document in the top 4? |
| `mrr` | How high was the first expected document ranked? (1.0 = always first) |
| `precision_at_k` | What fraction of the k positions contain distinct expected documents? |
| `recall_at_k` | What fraction of the distinct expected documents were found? |
| `ndcg_at_k` | How well are expected documents ranked, compared with an ideal ranking? (1.0 is ideal) |
| `keyword_coverage` | Does the answer contain the key facts? |
| `citation_rate` | Does the answer cite at least one source? |
| `refusal_accuracy` | Are out-of-scope questions refused? |
| `avg_prompt_tokens`, `avg_completion_tokens` | How many tokens a question costs (from the model's usage report; 0 for the stub). Used for cost per question in module 01. |
| `avg_latency_ms`, `p95_latency_ms` | How long a question takes, retrieval plus generation. |

These are cheap and deterministic. Model-graded metrics (groundedness, relevance) come in module 09.

The Python retrieval metrics use document IDs, deduplicated in the order of the retrieved chunks.
Here k is the service's chunk retrieval limit (normally 4), so there can be fewer than k
distinct documents; precision still divides by k. nDCG uses binary relevance and discounts
lower ranks. Recall and nDCG are 1 when no documents are expected, but summary retrieval
metrics average only answerable questions, excluding out-of-scope questions. Each item reports
its expected documents, precision, recall and nDCG.

The .NET twin runs the same golden set with `src/dotnet/Fernhollow.Eval`. Its tests check
that the .NET stub gives the same answers and existing metrics as [results/stub.json](results/stub.json),
so regenerate that file when the Python app or golden set changes
([src/dotnet/README.md](../src/dotnet/README.md)). The new retrieval metrics and nDCG gate
are currently Python-only.

## Results

| Date | Profile | Model | hit_rate | mrr | keyword_coverage | citation_rate | refusal_accuracy | File |
|---|---|---|---|---|---|---|---|---|
| 2026-12-24 | stub (original 27) | stub-extractive + hashing embeddings | 0.958 | 0.938 | 0.812 | 1.0 | 0.667 | [before C04.1](results/stub-2026-12-24-C04.1-before.json) |
| 2026-12-24 | stub (expanded 37) | stub-extractive + hashing embeddings | 0.871 | 0.855 | 0.699 | 0.968 | 0.500 | [after C04.1](results/stub-2026-12-24-C04.1-after.json); [parity reference](results/stub.json) |
| _after the first deployment_ | payg | gpt-5.4-mini + text-embedding-3-small | _pending real run_ | | | | | |
| _later_ | local | llama3.2:3b + nomic-embed-text | _pending real run_ | | | | | |

**How to read the stub rows.** The stub copies sentences sharing words with the question and uses word-hash embeddings. These runs test the pipeline without a network; they do not measure real-model quality. Scores before and after are on different question sets, so the drop reflects harder cases rather than a pipeline change.

<details>
<summary>Which questions fail, and what CI checks</summary>

In the expanded set, q26, q27 and q28 miss the expected document; q25 and q30 miss required answers; q29 finds only one of two expected documents and misses a required answer; x01, x04 and x06 are not refused. So the stub answers three of the six questions that it should refuse (`refusal_accuracy` 0.500): it compares words, and these questions share words with a manual. These are known stub limitations, not acceptable real-world safety guidance.

The expanded set's stub nDCG@k is 0.847. CI now gates hit rate at 0.87 and nDCG@k at 0.84 (previously 0.9 for each), reflecting the measured harder-set baseline. Another missed answerable document would fail the hit-rate gate. These are regression checks, not quality targets.

</details>

## Run it

```bash
python scripts/run_eval.py --profile stub      # no network
python scripts/run_eval.py --profile local     # docker compose running
python scripts/run_eval.py --profile payg      # after azd up
```

Results go to `eval/results/<profile>-<date>.json`. When a challenge asks for evidence, commit the before and after files and add a row to the table above.
To enforce an nDCG threshold, add `--min-ndcg 0.84`; the command exits nonzero if the
rounded summary nDCG falls below the threshold.

## Adding questions

Add a line to `golden.jsonl`. Keep questions realistic, use only facts from `data/docs`, and give each a new `id`. Adding a hard question that today's pipeline fails is a great first contribution.

## Other test sets (module 09)

| File | What it holds | Used by |
|---|---|---|
| [agent_cases.jsonl](agent_cases.jsonl) | Questions for the technician agent, with the tools it must use | `python scripts/run_quality.py agent` |
| [judge_sample.jsonl](judge_sample.jsonl) | Answers that a person has already scored, to check the judge | `python scripts/run_quality.py judge` |
| [attacks.jsonl](attacks.jsonl) | Attacks and harmless questions that only look dangerous | `python scripts/run_quality.py attacks` |
