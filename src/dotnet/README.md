# Fernhollow Assist, .NET edition

A C# twin of the Python reference app: the same endpoints, answers, settings and golden set. Why it exists and how it was built: [ADR 0009](../../docs/architecture/adr/0009-dotnet-twin-of-the-reference-app.md).

| Project | What it is | Python twin |
|---|---|---|
| `Fernhollow.Core` | Chunking, retrieval (in-memory, Qdrant, Azure AI Search), RAG, evaluation, stubs | `src/fernhollow` |
| `Fernhollow.Api` | ASP.NET Core minimal API: `GET /`, `GET /health`, `POST /api/chat` | `src/api` |
| `Fernhollow.Eval` | Runs the golden set and writes the same result JSON | `python -m fernhollow.evaluation` |
| `Fernhollow.Tests` | xUnit v3 tests, including a parity test against the Python stub | `tests/` |

## What you need

The .NET 10 SDK (the current LTS). On Windows:

```powershell
winget install Microsoft.DotNet.SDK.10
```

Then open a new terminal and check with `dotnet --list-sdks`. Other systems: [Install .NET](https://learn.microsoft.com/dotnet/core/install/).

## Run it with no Azure account (stub)

From the repository root, in PowerShell:

```powershell
$env:LLM_PROVIDER = "stub"; $env:SEARCH_PROVIDER = "memory"; $env:MIN_RETRIEVAL_SCORE = "0.2"
dotnet run --project src/dotnet/Fernhollow.Api -- --urls http://localhost:8000
```

Open <http://localhost:8000> and ask "What is the wind speed limit for climbing the tower?". On macOS or Linux, set the variables with `export` instead.

## Tests and the eval gate

```powershell
cd src/dotnet
dotnet test --solution Fernhollow.slnx
cd ../..
dotnet run --project src/dotnet/Fernhollow.Eval -- --out eval-dotnet-stub.json --min-hit-rate 0.87
```

Run `dotnet test` from `src/dotnet`: `global.json` there turns on Microsoft.Testing.Platform, which `dotnet test` needs for xUnit v3 on the .NET 10 SDK. The eval reads the same environment variables as the API; with the stub values above it gives the same scores as the Python stub.

`GoldenParityTests` compares every stub answer with `eval/results/stub.json`. If you change the Python app or the golden set, regenerate that file with the stub variables above and `$env:PYTHONPATH = "src"; python -m fernhollow.evaluation --out eval/results/stub.json` ([eval/README.md](../../eval/README.md)), then run the .NET tests: a failure means the two apps no longer match.

## Few-shot prompt experiment

The JSON prompt is opt-in with `ANSWER_FORMAT=json`; worked examples are independently
controlled by `FEW_SHOT_EXAMPLES=true|false`. Compare both settings in one run against the
same golden file and local profile:

```powershell
$env:LLM_PROVIDER = "openai_compatible"
$env:SEARCH_PROVIDER = "memory"
$env:LOCAL_CHAT_MODEL = "llama3.2:3b"
$env:LOCAL_EMBEDDING_MODEL = "nomic-embed-text"
$env:ANSWER_FORMAT = "json"
dotnet run --project src/dotnet/Fernhollow.Eval -- --few-shot-experiment --out eval/results/few-shot-llama32-3b.json
```

Change `LOCAL_CHAT_MODEL` to another installed model tag (for example, `llama3.1:8b`) and
choose a distinct `--out` path to measure another model size. The evaluator records both
variants, answer-quality metrics, valid-JSON parse rate and prompt tokens. Local inference API
cost is reported as $0 per 1,000 questions; this excludes hardware and electricity. See the
[experiment report](../../docs/experiments/few-shot.md).

## Settings

The same environment variables as the Python app ([.env.example](../../.env.example), [profiles](../../docs/profiles.md)): `LLM_PROVIDER`, `SEARCH_PROVIDER`, `AZURE_OPENAI_ENDPOINT`, `AZURE_AI_CHAT_DEPLOYMENT`, `AZURE_SEARCH_ENDPOINT`, `TOP_K`, `MIN_RETRIEVAL_SCORE`, `ANSWER_FORMAT` (`text` or `json`) and `FEW_SHOT_EXAMPLES` (`true` or `false`). Two differences:

- `AZURE_SEARCH_API_VERSION` is not used: the `Azure.Search.Documents` SDK picks its own REST API version.
- A relative `DATA_DIR` is also looked for in parent folders, because `dotnet run --project` starts in the project folder.

## Deploy it with azd: not yet

The azd switch is not wired yet: `azure.yaml` still deploys only the Python API. It lands after the live Python deploy check passes; until then the .NET app runs locally and in CI (`dotnet run`, `dotnet test`, `docker build`).

The plan ([ADR 0009](../../docs/architecture/adr/0009-dotnet-twin-of-the-reference-app.md)): one setting, `API_STACK`, picks the Python or .NET image for the same Container App, Bicep and identity. `src/Dockerfile.api` is ready for it and CI builds it both ways, but `azure.yaml` does not use it yet, so setting `API_STACK` today does nothing. Nothing about the .NET app has been run in Azure: see [verification log](../../docs/maintainers/verification-log.md).

## Container

```powershell
docker build -f src/dotnet/Dockerfile -t fernhollow-api-dotnet .
```

Build from the repository root, like the Python image: the image includes the shared chat page and `data/docs`.

## Next (phase 2)

C# starters for modules 01 to 05, so .NET learners do the tasks in C#. Agents (modules 06 to 08) will use Microsoft Agent Framework ([ADR 0010](../../docs/architecture/adr/0010-agents-in-dotnet-with-agent-framework.md)).
