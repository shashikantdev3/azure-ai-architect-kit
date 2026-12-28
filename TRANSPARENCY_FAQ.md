# Responsible AI: Transparency FAQ

## What is Fernhollow Assist?

A question-answering assistant for a fictional wind turbine maintenance company. It searches a small set of synthetic documents (manuals, safety procedures, policies) and asks a language model to answer only from what it found, with numbered citations.

## What is it for?

Learning. It shows how to design, deploy, evaluate and secure a retrieval-augmented generation (RAG) system on Azure. It is the starting point that learners extend in the course modules.

## What is it not for?

- Real safety decisions. The documents are invented. Never use them for real turbine work.
- Production use without your own review of security, privacy, evaluation and operations.
- Questions outside the documents. It is built to say "I don't know" in that case.

## How was it evaluated?

With a golden set of 37 questions in [eval/golden.jsonl](eval/golden.jsonl): 31 answerable and 6 out of scope. We measure retrieval (did it find the right document?) and answers (does it cite sources, include the key facts, and refuse out-of-scope questions?). Results and their dates are in [eval/README.md](eval/README.md). Results from the stub model only prove the pipeline works; they say nothing about answer quality. Real-model scores are added only after a real run.

## What are the limits, and how do we reduce them?

| Limit | Mitigation |
|---|---|
| The model can still state something the sources do not say. | System prompt rules, citations shown to the user, evaluation; module 09 adds groundedness evaluation. |
| Retrieval can miss the right passage. | Hybrid search in Azure; module 05 adds semantic ranking and retrieval experiments. |
| Prompt injection through documents or questions. | Sources are marked as data in the prompt; module 09 adds Prompt Shields and red teaming. |
| A safety question gets a confident but incomplete answer. | The prompt forbids advising to skip safety steps; the UI tells users to check the cited source. |

## What settings matter?

- `TOP_K` (how many chunks reach the model) and `SEARCH_MODE` (hybrid, vector or keyword).
- `MIN_RETRIEVAL_SCORE` (below this, the app says "I don't know" without calling the model).
- The model choice (`AZURE_AI_CHAT_MODEL`). Re-run the evaluation after you change any of these.
