# C04.3: Chunking experiment

## Goal

Compare chunk size and overlap using the same golden evaluation set and the
.NET stub pipeline. The goal is to find a configuration that maintains
retrieval quality without creating unnecessarily large chunks or indexes.

## Setup

- Application: .NET Fernhollow Assist
- Model: stub
- Retriever: in-memory
- Questions: 27 from `eval/golden.jsonl`
- Azure: not used
- Metrics: hit rate and mean reciprocal rank (MRR)

## Results

| Maximum chunk characters | Overlap characters | Chunk count | Hit rate | MRR |
|---:|---:|---:|---:|---:|
| 600 | 100 | 47 | 0.958 | 0.938 |
| 1200 | 150 | 47 | 0.958 | 0.938 |
| 1800 | 200 | 47 | 0.958 | 0.938 |

The three runs produced identical hit rate and MRR. With this test set and
stub configuration, changing chunk size and overlap did not measurably change
these retrieval metrics.

## Recommendation

Use **1200 characters maximum with 150 characters overlap** as the default
for now. It preserves the existing baseline and performed as well as the two
other tested configurations on hit rate and MRR. The current results do not
show a retrieval-quality reason to change the default.

After checking the chunk counts, revisit this recommendation if another
configuration produces substantially fewer chunks without lowering retrieval
quality. Larger chunks may also provide more context per result, while smaller
chunks may provide more focused passages; this stub evaluation cannot
reliably determine which gives better generated answers.

## Limitations

These runs use a deterministic stub model and hash-based embeddings. They are
useful for checking the pipeline and comparing these configurations against
the current golden set, but they do **not** predict the quality of a real
embedding model or language model.