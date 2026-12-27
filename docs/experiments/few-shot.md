# Few-shot JSON prompting on local models

## Question

Do two short worked examples improve answer quality or valid-JSON response rate enough to
justify the extra prompt tokens? Both variants use `ANSWER_FORMAT=json`, the same .NET
application, local profile, and `eval/golden.jsonl` (37 questions). The only changed variable
is `FEW_SHOT_EXAMPLES`.

## Method

Each model is evaluated twice by one invocation of the .NET evaluator. It records answer
quality (`hit_rate`, `mrr`, `keyword_coverage`, `citation_rate`, `refusal_accuracy`), JSON
parse rate (valid replies / model replies), average reported prompt tokens, and per-variant
items. Any question with no model reply is excluded from the parse-rate denominator. Local
model API cost is $0 per 1,000 questions; this does not include hardware or electricity.
Both runs used `LLM_PROVIDER=openai_compatible`, `SEARCH_PROVIDER=memory`, and the same
`nomic-embed-text` embedder. No Azure service was used.

Run from the repository root after starting Ollama and pulling the chat and embedding models:

```powershell
$env:LLM_PROVIDER = "openai_compatible"
$env:SEARCH_PROVIDER = "memory"
$env:LOCAL_EMBEDDING_MODEL = "nomic-embed-text"
$env:ANSWER_FORMAT = "json"
$env:LOCAL_CHAT_MODEL = "llama3.2:3b"
dotnet run --project src/dotnet/Fernhollow.Eval -- --few-shot-experiment --out eval/results/few-shot-llama32-3b.json

$env:LOCAL_CHAT_MODEL = "llama3.1:8b"
dotnet run --project src/dotnet/Fernhollow.Eval -- --few-shot-experiment --out eval/results/few-shot-llama31-8b.json
```

The result files include the profile, model, golden-set path, both summaries, item results,
token counts, and cost basis. Keep the golden set, embedding model, and other profile settings
unchanged between model runs.

## Results

The 3B and 8B pairs ran on 2026-12-26 and 2026-12-27 respectively, with Ollama
`llama3.2:3b` and `llama3.1:8b` (both Q4_K_M), `nomic-embed-text`, the `local` profile, and
the same 37-question golden set in each variant.

| Model size | Model | Variant | Hit rate | MRR | Keyword coverage | Citation rate | Refusal accuracy | JSON parse rate | Avg prompt tokens | Cost / 1,000 questions |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Small | [llama3.2:3b results](../../eval/results/few-shot-llama32-3b.json) | Zero-shot | 1.000 | 1.000 | 0.871 | 0.935 | 1.000 | 0.946 (35/37) | 629.27 | $0.00* |
| Small | [llama3.2:3b results](../../eval/results/few-shot-llama32-3b.json) | Few-shot | 1.000 | 1.000 | 0.919 | 1.000 | 1.000 | 0.973 (36/37) | 800.27 | $0.00* |
| Medium | [llama3.1:8b results](../../eval/results/few-shot-llama31-8b.json) | Zero-shot | 1.000 | 1.000 | 0.876 | 0.903 | 1.000 | 0.757 (28/37) | 619.27 | $0.00* |
| Medium | [llama3.1:8b results](../../eval/results/few-shot-llama31-8b.json) | Few-shot | 1.000 | 1.000 | 0.973 | 1.000 | 1.000 | 0.973 (36/37) | 790.27 | $0.00* |

_*Local inference API charges only; hardware and electricity are excluded._

## Recommendation by model size

- **Small (3B):** prefer few-shot when answer quality and valid JSON matter more than prompt
  size. It raised keyword coverage by 4.8 percentage points and parse rate by 2.7 points for
  171 more prompt tokens per question; average latency increased by 1.24 seconds. Use zero-shot
  when minimizing prompt tokens or latency is the priority.
- **Medium (8B):** prefer few-shot. It raised keyword coverage and parse rate by 9.7 and 21.6
  percentage points respectively (28/37 to 36/37 valid JSON), and citation rate by 9.7 points,
  for 171 more prompt tokens per question. Average latency increased by 5.78 seconds. The
  quality and parse improvements outweigh that overhead when reliable structured replies matter.
