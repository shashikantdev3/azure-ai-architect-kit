# Chunking experiment

## Python results

The Python stub profile used the 9 sample documents and the original 27-question
golden set. The in-memory retriever and hashing embedder ran locally with
`TOP_K=4` and `MIN_RETRIEVAL_SCORE=0.2`. Each run built a fresh in-memory index;
no Azure services were used. Hit rate and MRR are calculated over the 24
answerable questions.

| `CHUNK_MAX_CHARS` | `CHUNK_OVERLAP` | Chunks | Hit rate | MRR | Keyword coverage |
|---:|---:|---:|---:|---:|---:|
| 100 | 20 | 48 | 0.958 | 0.938 | 0.792 |
| 200 | 25 | 47 | 0.958 | 0.938 | 0.812 |
| 400 | 50 | 47 | 0.958 | 0.938 | 0.812 |
| 800 | 100 | 47 | 0.958 | 0.938 | 0.812 |
| 1200 (default) | 150 (default) | 47 | 0.958 | 0.938 | 0.812 |
| 2000 | 250 | 47 | 0.958 | 0.938 | 0.812 |

Most sample sections did not exceed the target because chunks split only at
paragraph boundaries. This explains why many configurations produced the same
47 chunks and scores. The smallest setting made one extra chunk and had lower
keyword coverage. The size is a target for section bodies, not a hard maximum:
a single paragraph or copied overlap can exceed it, and the section heading is
added separately. Changing both settings together does not isolate the effect
of overlap.

## .NET results

The .NET stub and in-memory retriever were run against the current
37-question `eval/golden.jsonl` with the 9 sample documents. Each run ingested
the documents into a fresh in-memory index. Hit rate and MRR are over the
answerable questions. No Azure services were used.

| Maximum chunk characters | Overlap characters | Chunk count | Hit rate | MRR | Keyword coverage |
|---:|---:|---:|---:|---:|---:|
| 150 | 20 | 48 | 0.871 | 0.855 | 0.683 |
| 600 | 100 | 47 | 0.871 | 0.855 | 0.699 |
| 1200 (default) | 150 (default) | 47 | 0.871 | 0.855 | 0.699 |
| 1800 | 200 | 47 | 0.871 | 0.855 | 0.699 |

The 600/100, 1200/150 and 1800/200 runs all produced 47 chunks. The sample
sections are short enough that these settings did not trigger additional
paragraph-boundary splits. The smaller 150/20 setting produced 48 chunks and
keyword coverage of 0.683, compared with 0.699 for the other three settings;
hit rate and MRR stayed the same. The splitter does not split a single
paragraph. A synthetic long-document test verifies that long paragraphs are
split into multiple chunks and that overlap from the preceding chunk is
retained.

## Recommendation

Keep the 1200/150 defaults: the 150/20 run created one extra chunk and had
lower keyword coverage, while no tested setting improved hit rate or MRR.
This supports retaining the baseline, not a claim that the settings are
equivalent. The synthetic test checks splitting and overlap behavior, but the
sample corpus does not contain enough long sections to compare their impact
well.

## Limitations

The Python and .NET runs use deterministic stub models and hash-based
embeddings. They are useful for checking the pipeline and comparing settings
against the golden set, but do **not** predict real-model quality. Chunk count
is a proxy for index size, not a measurement of actual storage or query cost.

## Reproduce .NET results

From the repository root in PowerShell, run each configuration with the
updated golden set:

```powershell
$env:LLM_PROVIDER = "stub"
$env:SEARCH_PROVIDER = "memory"
$env:MIN_RETRIEVAL_SCORE = "0.2"
$env:CHUNK_MAX_CHARS = "150"
$env:CHUNK_OVERLAP = "20"
dotnet run --project src/dotnet/Fernhollow.Eval -- --out eval/results/dotnet-chunk-150.json
```

Repeat with each row's settings and a distinct output file. The result JSON
records the chunk count and summary metrics. Rerun after changing the golden
set so all rows use the same questions.

## Reproduce Python results

From the repository root in PowerShell, use the Python environment with the
project dependencies installed:

```powershell
$env:PYTHONPATH = "src"
$env:LLM_PROVIDER = "stub"
$env:SEARCH_PROVIDER = "memory"
$env:DEPLOYMENT_PROFILE = "stub"
$env:MIN_RETRIEVAL_SCORE = "0.2"
$env:TOP_K = "4"
$env:EMBEDDING_DIMENSIONS = "256"
$env:DATA_DIR = "data/docs"
$env:CHUNK_MAX_CHARS = "400"
$env:CHUNK_OVERLAP = "50"
python -m fernhollow.ingest
python -m fernhollow.evaluation
```

Repeat with each pair in the Python results table. The ingestion command prints
the chunk count; the evaluation command reports metrics. For persistent Qdrant
or Azure AI Search indexes, use a fresh index or rebuild it before comparing
settings because upserts do not remove obsolete chunks.
