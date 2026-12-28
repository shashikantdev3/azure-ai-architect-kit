# ADR 0002: Use Azure AI Search with hybrid search as the retrieval store

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Answers must come from the right passage of the right document. Technicians use exact terms (fault codes like `Y-310`, part numbers like `FH-GBX-FLT-08`) and loose wording ("what do I do before going up"). Pure vector search is weak on exact codes; pure keyword search is weak on paraphrases.

## Options

| Option | For | Against |
|---|---|---|
| **Azure AI Search (Foundry IQ)** | Hybrid search with Reciprocal Rank Fusion, semantic ranker, agentic retrieval, Entra ID data-plane roles, private endpoints, a Free tier | Free tier is small (50 MB, 3 indexes) and has no private endpoint |
| Cosmos DB vector search | One store for data and vectors, free tier | Hybrid search exists; the built-in ranking step is still preview (2026-11-17). Compared in module 14 and challenge C03.1 |
| PostgreSQL with pgvector | Familiar SQL | Another service to run; no built-in semantic ranking |
| Qdrant | Simple, good for local work | Not a managed Azure service; we use it only in the `local` profile |

## Decision

Azure AI Search, hybrid mode by default (`SEARCH_MODE=hybrid`), index created by code so learners can see and change it. Free tier in `payg` to keep cost near zero; Basic in `secure` because Free has no private endpoint.

## Consequences

- Only one Free search service is allowed per subscription. If a learner already has one, they set `AZURE_SEARCH_SKU=basic` (about 74 USD a month).
- Semantic ranker and agentic retrieval are left for module 05, so learners can measure their effect with the eval.
- Hybrid scores (RRF) are on a different scale from cosine scores, so `MIN_RETRIEVAL_SCORE` must be tuned per search mode.
