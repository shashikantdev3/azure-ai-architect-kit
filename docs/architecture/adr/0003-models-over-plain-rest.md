# ADR 0003: Call models and Search over plain REST with Entra ID

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

The same code must talk to Microsoft Foundry (cloud), Ollama and Foundry Local (laptop), and a stub (CI). Azure SDKs change fast: `azure-ai-inference` was retired in 2026, and `azure-ai-projects` 2.x is not compatible with 1.x. Learners should see exactly what goes over the wire.

## Decision

- Models: call the OpenAI-compatible `/chat/completions` and `/embeddings` routes with `httpx`. Foundry is reached at `https://<resource>.openai.azure.com/openai/v1`, with a bearer token from `DefaultAzureCredential`. Local servers use the same routes with no auth.
- Search: call the AI Search REST API (`api-version=2024-07-01`, GA) with a bearer token for `https://search.azure.com/.default`.
- Use `azure-identity` for tokens, and nothing else from the Azure SDKs in the baseline.

## Consequences

- One small client class covers every provider, and tests use a fake HTTP transport, so CI needs no network.
- We use Chat Completions, which every provider here supports. Foundry's newer Responses API and agents come in modules 06 to 08, where the Foundry SDK (`azure-ai-projects`) and Microsoft Agent Framework are the right tools.
- We maintain a little REST code ourselves. That is acceptable for about 200 lines.
- Learners must keep the API version in mind. Moving to a newer Search API version is a challenge.
