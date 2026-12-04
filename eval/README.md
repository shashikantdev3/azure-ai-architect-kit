# Evaluation

The golden set and results for Fernhollow Assist. Code: `src/fernhollow/evaluation.py`.

## The golden set

[golden.jsonl](golden.jsonl) has 27 synthetic questions:

- 24 **answerable**, each with the document that should be found (`expected_docs`) and words the answer must contain (`must_include`).
- 3 **out of scope** (stock prices, recipes, sport), which must get "I don't know".

## Metrics

| Metric | Question it answers |
|---|---|
| `hit_rate` | Did retrieval find an expected document in the top 4? |
| `mrr` | How high was the first expected document ranked? (1.0 = always first) |
| `keyword_coverage` | Does the answer contain the key facts? |
| `citation_rate` | Does the answer cite at least one source? |
| `refusal_accuracy` | Are out-of-scope questions refused? |
| `avg_prompt_tokens`, `avg_completion_tokens` | How many tokens a question costs (from the model's usage report; 0 for the stub). Used for cost per question in module 01. |
| `avg_latency_ms`, `p95_latency_ms` | How long a question takes, retrieval plus generation. |

These are cheap and deterministic. Model-graded metrics (groundedness, relevance) come in module 09.

The .NET twin runs the same golden set with `src/dotnet/Fernhollow.Eval` and writes the same JSON. Its tests check that the .NET stub gives the same answers as [results/stub.json](results/stub.json), so regenerate that file when the Python app or the golden set changes ([src/dotnet/README.md](../src/dotnet/README.md)).

## Results

| Date | Profile | Model | hit_rate | mrr | keyword_coverage | citation_rate | refusal_accuracy | File |
|---|---|---|---|---|---|---|---|---|
| 2026-12-03 | stub | stub-extractive + hashing embeddings | 0.958 | 0.938 | 0.812 | 1.0 | 0.667 | [results/stub.json](results/stub.json) |
| _Sunday_ | payg | gpt-5.4-mini + text-embedding-3-small | _pending real run_ | | | | | |
| _later_ | local | llama3.2:3b + nomic-embed-text | _pending real run_ | | | | | |

**How to read the stub row.** The stub "model" copies sentences that share words with the question, and the stub embeddings are word hashes. The row proves the pipeline and the harness work end to end, with no network. It says nothing about AI quality. Its imperfect refusal score is expected: a word-matching stub cannot tell that "Fernhollow shares" is off-topic. CI fails if the stub hit rate drops below 0.9, which catches broken chunking or retrieval code.

## Run it

```bash
python scripts/run_eval.py --profile stub      # no network
python scripts/run_eval.py --profile local     # docker compose running
python scripts/run_eval.py --profile payg      # after azd up
```

Results go to `eval/results/<profile>-<date>.json`. When a challenge asks for evidence, commit the before and after files and add a row to the table above.

## Adding questions

Add a line to `golden.jsonl`. Keep questions realistic, use only facts from `data/docs`, and give each a new `id`. Adding a hard question that today's pipeline fails is a great first contribution.
