# Verification: what is proven, and what is not

Rule: nothing is marked **Proven** without a run log (a CI run, a deploy-test run, or a dated note with output). Everything else is **Not yet proven**. Last updated: 2026-12-13 (section 2, from the CI runs).

## 1. Proven locally (2026-12-03, on the maintainer's laptop, Windows 11, Python 3.12.10)

| Check | How | Result |
|---|---|---|
| Unit tests | `pytest` | 36 passed (3 of them for `src/Dockerfile.api`); starter solutions 01: 9, 02: 11, 03: 10, 04: 8, 05: 7 passed |
| Lint and format | `ruff check .` and `ruff format --check .` | clean |
| Evaluation harness, stub model | `python -m fernhollow.evaluation` with `LLM_PROVIDER=stub` | hit rate 0.958, MRR 0.938, refusal 0.667 (see [eval/README.md](../eval/README.md)) |
| Cost labels, relative links, no keys | `scripts/check_*.py` | pass |
| Docs site builds | `mkdocs build --strict` | pass |
| API runs in stub mode | `scripts/run_local.py --mode stub`, then `/health` and `/api/chat` | pass |
| Bicep compiles and lints | Bicep CLI 0.49.2: `bicep build infra/main.bicep` and `bicep lint` on main and every module | pass, no warnings (2026-12-03, after fixing the error the first CI run found) |
| `azure.yaml` against the azd schema | `check-jsonschema` with the azd v1.0 schema | pass |
| Module 03 and 05 scripts, stub mode | `try_search.py` (similar, search, compare), `analyse_results.py` (analyse, compare), the Task 05.3 threshold sweep and a Task 05.4 custom golden file | run, output as the tasks describe (stub compare: vector hit rate 0.958, keyword 1.000, hybrid 1.000) |
| .NET build and tests (2026-12-04, .NET SDK 10.0.404) | `dotnet build src/dotnet/Fernhollow.slnx -c Release`, then `dotnet test` in `src/dotnet` | build clean with warnings as errors; 27 tests passed, including the golden-set parity test: every stub answer, retrieved document list and summary metric matches `eval/results/stub.json` |
| .NET eval gate, stub (2026-12-04) | `Fernhollow.Eval` with the stub variables and `--min-hit-rate 0.9` | hit rate 0.958, MRR 0.938, keyword coverage 0.812, refusal 0.667: the same as Python |
| .NET API runs in stub mode (2026-12-04) | `dotnet run --project src/dotnet/Fernhollow.Api`, then `/health`, `/`, `/api/chat` (answer has "15 m/s" and a citation), and an empty question gives 422 | pass |
| `src/Dockerfile.api` agrees with the real Dockerfiles (2026-12-04) | `tests/test_api_stack.py`: its stages match `src/api/Dockerfile` and `src/dotnet/Dockerfile`. Not wired into `azure.yaml` yet | pass. No Docker on the laptop, so no image was built locally |

The laptop has no az, azd or Docker, so these were **not** run locally: container build, docker compose, any Azure step. Compiling Bicep does not prove it deploys: only section 3 proves that.

## 2. Proven by CI on GitHub

All checks are green on `main` as of commit `076d3bb` (2026-12-04 UTC): [CI](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47405953267), [external links](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47881389075) (weekly run, 2026-12-07) and [docs site](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47405953643). Dates below are UTC.

| Check | Workflow job | First green | Date | Evidence |
|---|---|---|---|---|
| Lint, tests, stub eval gate | `ci.yml` / python | `cf4315b` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47031210444) |
| `bicep build` and `bicep lint` | `ci.yml` / infra | `8ad1af7` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47032878256) |
| `azure.yaml` against the azd schema | `ci.yml` / infra | `8ad1af7` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47032878256) |
| Markdown lint, links, cost labels, no keys, docs build | `ci.yml` / docs | `cf4315b` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47031210444) |
| Secret scan | `ci.yml` / security | `cf4315b` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47031210444) |
| Container builds and answers in stub mode; compose file valid | `ci.yml` / container | `cf4315b` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47031210444) |
| .NET build, tests, stub eval gate, .NET image answers in stub mode, `src/Dockerfile.api` builds for both `API_STACK` values and with the classic builder | `ci.yml` / dotnet | `f2082f3` (pull request 14) | 2026-12-04 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47405166279) |
| External links | `links.yml` / lychee | `8ad1af7` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47032878304) |
| Docs site published | `docs.yml` / deploy | `8ad1af7` | 2026-12-03 | [run](https://github.com/shashikantdev3/azure-ai-architect-kit/actions/runs/47033370839) |

The first push (`cf4315b`) shows as failed overall: its infra job stopped on a Bicep type error (search tier), and the links and docs site workflows failed too. The next commit fixed the Bicep error and the links, and the docs site was published once GitHub Pages was turned on.

## 3. Proven by a real Azure deployment

Nothing yet. Every row below needs a real test.

| Claim | Profile | Status |
|---|---|---|
| `azd up` provisions all resources without errors | payg | Not yet proven |
| Model deployments succeed with `gpt-5.4-mini` and no version set | payg | Not yet proven |
| Foundry and Search accept Entra ID tokens with local auth off | payg | Not yet proven |
| Token scope `https://ai.azure.com/.default` works on the `/openai/v1` route | payg | Not yet proven |
| AI Search Free accepts `disableLocalAuth: true` and RBAC data-plane access | payg, free | Not yet proven |
| postprovision builds the index (with retries for role delay) | payg | Not yet proven |
| Remote image build in ACR with context `../..` and `docker.path: ./Dockerfile` | payg | Not yet proven |
| After Sunday (switch not wired yet): ACR remote build of `src/Dockerfile.api`, and azd substituting `${API_STACK=python}` in `docker.buildArgs` (Learn does not document substitution in `buildArgs`) | payg | Not yet wired |
| After Sunday (switch not wired yet): with `API_STACK=dotnet`, `azd deploy` builds the .NET image in ACR, and the app answers with citations at the public URL | payg | Not yet wired |
| .NET API signs in with managed identity: the `OpenAI` package with `BearerTokenPolicy` on `/openai/v1`, and `Azure.Search.Documents` with `DefaultAzureCredential` | payg | Not yet proven |
| .NET API reads an index built by the Python postprovision hook (same field names) | payg | Not yet proven |
| .NET API telemetry reaches Application Insights | payg | Not yet proven |
| .NET API with Ollama and Qdrant (`local` settings) | local | Not yet proven |
| The app answers with citations at the public URL | payg | Not yet proven |
| Telemetry reaches Application Insights | payg | Not yet proven |
| Budget is created with Owner contact role and no email | payg | Not yet proven |
| Re-running `azd provision` keeps the deployed image (`SERVICE_API_RESOURCE_EXISTS`) | payg | Not yet proven |
| `azd provision` in free profile, then local API with Ollama and AI Search Free | free | Not yet proven |
| prepackage hook stops `azd deploy` in free profile with a clear message | free | Not yet proven |
| Private endpoints, DNS zones and VNet-integrated Container Apps work | secure | Not yet proven |
| App builds the private index on startup | secure | Not yet proven |
| `azd down --force --purge` leaves nothing behind | all | Not yet proven |
| deploy-test workflow with OIDC end to end | payg | Not yet proven |
| docker compose `local` profile end to end (Ollama + Qdrant) | local | Not yet proven |
| Real-model eval scores | payg, local | Not yet proven |
| `full` profile: Search Basic with 2 replicas, app min 1 replica, no log cap, budget 1000 | full | Not yet proven |
| Bring your own model endpoint: no Foundry created, app uses the given deployment names | payg + existing | Not yet proven |
| Roles on an existing resource in another resource group via `AZURE_EXISTING_*_RESOURCE_ID` | payg + existing | Not yet proven |
| Bring your own search service: no search created, index built in it | payg + existing | Not yet proven |
| Provisioned throughput deployment type accepted (`GlobalProvisionedManaged`) | full | Not yet proven (costly; only if Dev wants) |
| `run_local.py --mode env` with a `.env` pointing at existing Azure resources | env | Not yet proven |
| `LOG_DAILY_CAP_GB=-1` sets no cap on Log Analytics | full | Not yet proven |
| Azure reports `usage` (prompt and completion tokens) so the eval's token and cost columns fill in | payg | Not yet proven |
| Strict structured outputs (`response_format` json_schema) work on gpt-5.4-mini (Learn's supported list, dated 2026-08-24, does not name it) | payg | Not yet proven (Task 02.5) |
| Ollama follows `response_format` json_schema with `llama3.2:3b` | local | Not yet proven (Task 02.4) |
| A second deployment `chat-nano` (gpt-5.4-nano) can be added and evaluated next to `chat` | payg | Not yet proven (Task 01.5) |
| Semantic ranker works on the AI Search Free tier (Learn and the pricing page disagree) | free | Not yet proven (Task 05.5) |
| Search explorer steps in Tasks 03.6 and 05.5 match the current portal | free | Not yet proven |
| A local embedding model (`nomic-embed-text`) scores paraphrases higher than the stub in `try_search.py similar` | local | Not yet proven (Task 03.1) |

## 4. Sunday checklist (with the maintainer)

Do these in order. Copy each result (pass or fail, plus the key output) into section 3 with the date.

### A. Tools (15 minutes)

1. Install azd: `winget install microsoft.azd`. Check: `azd version` shows 1.40.0 or later.
2. Optional, for the `local` profile: install Docker Desktop with WSL 2.
3. From the repo root: `python scripts/check.py` passes. It runs the Bicep build only if the Bicep CLI is on PATH (azd keeps its own copy off PATH), so CI is the main Bicep check.

### B. Push and get CI green (15 minutes)

Done for `076d3bb`: see section 2. Repeat only if you push changes first.

1. Commit and push (commands are in the hand-over message).
2. GitHub, Actions tab: the **CI** workflow must be green. Fix anything red before deploying.
3. Record the run URL in section 2.

### C. payg from the laptop (45 minutes, under 1 USD)

1. `azd auth login`
2. `azd env new fh-sunday` and choose your subscription and `eastus`.
3. `azd env set DEPLOYMENT_PROFILE payg`
4. If the subscription already has a Free search service: `azd env set AZURE_SEARCH_SKU basic`.
5. `azd up`. Record: time taken, any errors. If model deployment fails on quota or version, record the exact error, then try `azd env set AZURE_AI_CHAT_MODEL gpt-5.4-nano` and `azd up` again.
6. Check the postprovision output says "Indexed 9 documents as N chunks".
7. `curl "$(azd env get-value SERVICE_API_URI)/health"` returns `"llm_provider": "azure"`.
8. Open the URL. Ask the three suggested questions. Each answer must cite a source.
9. `python scripts/run_eval.py --profile payg`. Commit the result file from `eval/results/`.
10. Azure portal: Application Insights, Transaction search, shows `/api/chat` requests.
11. Azure portal: Cost Management, Budgets, shows `budget-fh-sunday`.
12. Run `azd provision` again, then reload the app URL: it must still be Fernhollow Assist, not the hello-world page.
13. `azd down --force --purge`. Then confirm the resource group is gone, and the Foundry account is not in the "deleted resources" list (Foundry portal or `az cognitiveservices account list-deleted` if az is installed).

### D. deploy-test workflow with OIDC (30 minutes)

1. Follow [maintainers/deploy-test-setup.md](maintainers/deploy-test-setup.md) to create the Entra app, federated credential, GitHub environment and variables.
2. Actions, **Deploy test**, Run workflow, profile `payg`.
3. Approve the environment when asked.
4. The run must finish green and end with the teardown step. Download the artifact and record the eval scores.
5. Update the README badge row if needed.

### E. free profile (30 minutes, about 0 USD)

1. Start Ollama (Docker or the desktop app) and pull `llama3.2:3b` and `nomic-embed-text`.
2. `azd env new fh-free`, `azd env set DEPLOYMENT_PROFILE free`, `azd provision`.
3. `python scripts/run_local.py --mode free`, open <http://localhost:8000>, ask a question.
4. `azd deploy` must stop with the "free profile has no Container App" message.
5. Do Task 05.5 (semantic ranker on Free) and record the result in section 3.
6. `azd down --force --purge`.

### F. Bring your own resources (20 minutes, a few cents)

Do this after C, before tearing down, using the payg resources as if they were "existing" ones.

1. Note `AZURE_OPENAI_ENDPOINT` and `AZURE_SEARCH_ENDPOINT` from `azd env get-values`.
2. Copy `.env.example` to `.env`, set `LLM_PROVIDER=azure`, `SEARCH_PROVIDER=azure`, both endpoints, deployment names `chat` and `embedding`, and `AZURE_SEARCH_INDEX=fernhollow-byo`.
3. `python scripts/run_eval.py --profile env --ingest --label byo` must finish and write a result file.
4. Optional, with azd: a second environment `fh-byo` with `AZURE_EXISTING_OPENAI_ENDPOINT` and `AZURE_EXISTING_AI_RESOURCE_ID` set to the first environment's Foundry resource. `azd provision` must create no Foundry resource and must grant the new app identity its roles. Tear down `fh-byo` first, then the first environment.

### G. secure profile (optional, about 5 USD for a few hours)

Only if time allows; otherwise schedule it. Same as C with `DEPLOYMENT_PROFILE secure`. Extra checks: the app answers; `curl` to the search endpoint from the laptop fails; the app logs show "Indexed ... chunks on startup". Tear down the same day.

### H. full profile (optional, a few USD for an hour)

`azd env set DEPLOYMENT_PROFILE full`, `azd up`, check 2 search replicas and 1 warm app replica in the portal, then `azd down --force --purge` within the hour.

### I. local profile (optional, needs Docker)

`docker compose up -d --build`, wait for the models to download, ask a question, then `python scripts/run_eval.py --profile local` and commit the result.

## 5. Known risks to watch on Sunday

These are the places most likely to fail, based on what could not be checked offline:

1. **Bicep that compiles but fails at deploy time**: conditional module outputs with `!`, the `union()` on model properties, budget `contactEmails` as an empty list, the cross-resource-group `existing-roles` module scope, and the `filter()` lambda in it. The compiler accepts all of these; only Azure can reject them.
2. **Model version**: we leave the chat model version empty to get the default. If the API requires a version, set `AZURE_AI_CHAT_MODEL_VERSION`.
3. **Search Free with local auth off**: if Free rejects `disableLocalAuth`, use Basic for the test and record it.
4. **Token scope**: if Foundry returns 401, try `AZURE_AI_TOKEN_SCOPE=https://cognitiveservices.azure.com/.default` as an app setting and record which works.
5. **Role propagation**: the postprovision hook retries for 3 minutes. If it still fails, run `azd hooks run postprovision` after 5 minutes.
6. **No .NET deploy on Sunday**: `azure.yaml` is unchanged and deploys only the Python API. Wiring `API_STACK` into `azure.yaml` is the first item after Sunday, once the Python deploy passes (ADR 0009, step 2).
