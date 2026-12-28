# ADR 0009: A .NET twin of the reference app, chosen with one setting

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

Many teams that build on Azure write C#, not Python. They should get the same reference app, deployed by the same Bicep and azd setup, without a second set of infrastructure. Two things need deciding: how the .NET code talks to models and search, and how azd picks which API to deploy.

Facts checked on 2026-12-04:

- .NET 10 is the current LTS release (support ends 2028-11-14); .NET 11 is a shorter STS release ([.NET support policy](https://dotnet.microsoft.com/platform/support/policy/dotnet-core), updated 2026-11-10; [Install .NET on Windows](https://learn.microsoft.com/dotnet/core/install/windows), 2026-11-11).
- Learn's C# sample for the Azure OpenAI v1 API uses the `OpenAI` package with a `BearerTokenPolicy` from `Azure.Identity` and the scope `https://ai.azure.com/.default`, and no separate Azure OpenAI client ([API version lifecycle](https://learn.microsoft.com/azure/foundry/openai/api-version-lifecycle), 2026-05-13; [Supported languages](https://learn.microsoft.com/azure/foundry/openai/supported-languages), 2026-07-20). The latest stable `Azure.AI.OpenAI` is 2.1.0 (December 2024); newer builds are beta.
- `Microsoft.Extensions.AI` gives one interface for chat (`IChatClient`) and one for embeddings (`IEmbeddingGenerator`) across providers ([Microsoft.Extensions.AI](https://learn.microsoft.com/dotnet/ai/microsoft-extensions-ai), 2026-09-14).
- In `azure.yaml`, `docker.path` and `project` are fixed paths; the azd schema page lists environment variable substitution for `image`, `registry` and `tag` ([azure.yaml schema](https://learn.microsoft.com/azure/developer/azure-developer-cli/azd-schema), 2026-11-19). The azd source code also substitutes environment values in `docker.buildArgs` (`resolveDockerBuildArgs` in `cli/azd/pkg/project/framework_service_docker.go`), but Learn does not say so.

## Decision

- **Code:** `src/dotnet` holds `Fernhollow.Core` (chunking, retrieval, RAG, evaluation; the twin of `src/fernhollow`), `Fernhollow.Api` (ASP.NET Core minimal API with the same endpoints, JSON and status codes as `src/api`), `Fernhollow.Eval` (the golden-set runner) and `Fernhollow.Tests` (xUnit v3). The target is `net10.0`.
- **Models:** the `OpenAI` package on the Azure OpenAI v1 route with an Entra token, wrapped as `IChatClient` and `IEmbeddingGenerator` from `Microsoft.Extensions.AI`. Local servers (Ollama, Foundry Local) use the same package with a local endpoint. The stub model and stub embedder implement the same two interfaces.
- **Search:** the `Azure.Search.Documents` SDK with `DefaultAzureCredential`. The index has the same field names as the Python app's, so both apps can read one index.
- **Same behaviour:** same environment variables, same system prompt, same chunking and same stub. A test compares the .NET stub's answers with `eval/results/stub.json`, item by item.
- **One setting, in two steps:** the plan is `azd env set API_STACK dotnet` (default `python`), with `azure.yaml` passing `API_STACK` as a build argument to `src/Dockerfile.api`, whose last line, `FROM ${API_STACK}`, picks the Python or .NET stage. Both images listen on port 8000, so Bicep does not change.
  - Step 1 (now): `src/Dockerfile.api` exists, CI builds it for both values, and a test keeps its stages equal to the two real Dockerfiles. `azure.yaml` is unchanged and deploys only the Python API.
  - Step 2 (after the live Python deploy check passes): point `azure.yaml` at `src/Dockerfile.api` and add the build argument.

## Consequences

- The Python app does not change. Its own Dockerfile stays the one CI smoke-tests, and a unit test checks that the Python stage in `src/Dockerfile.api` has the same steps.
- The Python deploy route stays exactly as it was until step 2, so the first live check tests only the Python app. Step 2 adds a new route: the ACR remote build of `src/Dockerfile.api`, and azd substituting `${API_STACK=python}` in `buildArgs`, are listed as not yet proven in [verification log](../../maintainers/verification-log.md). If either fails after step 2, set `docker.path` back to `./Dockerfile` and remove `buildArgs`.
- Until step 2, .NET teams run the twin locally and in CI only.
- The .NET side uses SDKs, unlike the Python side's plain REST ([ADR 0003](0003-models-over-plain-rest.md)). That is on purpose: .NET teams should learn the SDKs they will use in their own projects, and `Microsoft.Extensions.AI` makes swapping providers a one-file change.
- Every feature now has two homes. New features land in Python first; porting one to .NET is a challenge, and the parity test shows when the two drift apart.
- Phase 2 adds C# starters for modules 01 to 05.
