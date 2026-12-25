# Verification log

For maintainers. The short version for visitors is [what is tested, and what is not](../verification.md).

Rule: nothing is marked **Proven** without a run log (a CI run, a deploy-test run, or a dated note with output). Everything else is **Not yet proven**. Last updated: 2026-12-25.

## 1. Proven locally (2026-12-03, on the maintainer's laptop, Windows 11, Python 3.12.10)

| Check | How | Result |
|---|---|---|
| Unit tests | `pytest` | 36 passed (3 of them for `src/Dockerfile.api`); starter solutions 01: 9, 02: 11, 03: 10, 04: 8, 05: 7 passed |
| Lint and format | `ruff check .` and `ruff format --check .` | clean |
| Evaluation harness, stub model | `python -m fernhollow.evaluation` with `LLM_PROVIDER=stub` | hit rate 0.958, MRR 0.938, refusal 0.667 (see [eval/README.md](../../eval/README.md)) |
| Cost labels, relative links, no keys | `scripts/check_*.py` | pass |
| Docs site builds | `mkdocs build --strict` | pass |
| API runs in stub mode | `scripts/run_local.py --mode stub`, then `/health` and `/api/chat` | pass |
| The first command, as a newcomer runs it (2026-12-25) | an unzipped copy, `python scripts/start.py`; pip took the packages from a folder with the files of the lock file, not from the internet | installed in 4 minutes with every hash checked, 194 MB; the page answers a question; the second start takes 6 seconds |
| Bicep compiles and lints | Bicep CLI 0.49.2: `bicep build infra/main.bicep` and `bicep lint` on main and every module | pass, no warnings (2026-12-03, after fixing the error the first CI run found) |
| `azure.yaml` against the azd schema | `check-jsonschema` with the azd v1.0 schema | pass |
| Module 03 and 05 scripts, stub mode | `try_search.py` (similar, search, compare), `analyse_results.py` (analyse, compare), the Task 05.3 threshold sweep and a Task 05.4 custom golden file | run, output as the tasks describe (stub compare: vector hit rate 0.958, keyword 1.000, hybrid 1.000) |
| .NET build and tests (2026-12-04, .NET SDK 10.0.404) | `dotnet build src/dotnet/Fernhollow.slnx -c Release`, then `dotnet test` in `src/dotnet` | build clean with warnings as errors; 27 tests passed, including the golden-set parity test: every stub answer, retrieved document list and summary metric matches `eval/results/stub.json` |
| .NET eval gate, stub (2026-12-04) | `Fernhollow.Eval` with the stub variables and `--min-hit-rate 0.9` | hit rate 0.958, MRR 0.938, keyword coverage 0.812, refusal 0.667: the same as Python |
| .NET API runs in stub mode (2026-12-04) | `dotnet run --project src/dotnet/Fernhollow.Api`, then `/health`, `/`, `/api/chat` (answer has "15 m/s" and a citation), and an empty question gives 422 | pass |
| `src/Dockerfile.api` agrees with the real Dockerfiles (2026-12-04) | `tests/test_api_stack.py`: its stages match `src/api/Dockerfile` and `src/dotnet/Dockerfile`. Not wired into `azure.yaml` yet | pass. No Docker on the laptop, so no image was built locally |

The laptop has no az, azd or Docker, so these were **not** run locally: container build, docker compose, any Azure step. Compiling Bicep does not prove it deploys: only section 3 proves that.

## 2. Proven by CI on GitHub

The first push (commit `cf4315b`) failed in two jobs. Both were fixed in the next commit. The rows below are from commit `931ef27` on main, 2026-12-25: every job was green. The link check needed a second try, because github.com refused some requests the first time.

| Check | Workflow job | Green on main |
|---|---|---|
| Lint, tests, stub eval gate | `ci.yml` / python | yes, `931ef27` |
| `bicep build` and `bicep lint` | `ci.yml` / infra | yes, `931ef27` |
| `azure.yaml` against the azd schema | `ci.yml` / infra | yes, `931ef27` |
| Markdown lint, links, cost labels, no keys, docs build | `ci.yml` / docs | yes, `931ef27` |
| Secret scan | `ci.yml` / security | yes, `931ef27` |
| Container builds and answers in stub mode; compose file valid | `ci.yml` / container | yes, `931ef27` |
| .NET build, tests, stub eval gate, .NET image answers in stub mode, `src/Dockerfile.api` builds for both `API_STACK` values and with the classic builder | `ci.yml` / dotnet | yes, `931ef27` |
| External links | `links.yml` / lychee | yes, `931ef27` |
| Docs site published | `docs.yml` / deploy | yes, `931ef27` |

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
| Later (switch not wired yet): ACR remote build of `src/Dockerfile.api`, and azd substituting `${API_STACK=python}` in `docker.buildArgs` (Learn does not document substitution in `buildArgs`) | payg | Not yet wired |
| Later (switch not wired yet): with `API_STACK=dotnet`, `azd deploy` builds the .NET image in ACR, and the app answers with citations at the public URL | payg | Not yet wired |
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
| Provisioned throughput deployment type accepted (`GlobalProvisionedManaged`) | full | Not yet proven (this one is expensive) |
| `run_local.py --mode env` with a `.env` pointing at existing Azure resources | env | Not yet proven |
| `LOG_DAILY_CAP_GB=-1` sets no cap on Log Analytics | full | Not yet proven |
| Azure reports `usage` (prompt and completion tokens) so the eval's token and cost columns fill in | payg | Not yet proven |
| Strict structured outputs (`response_format` json_schema) work on gpt-5.4-mini (Learn's supported list, dated 2026-08-24, does not name it) | payg | Not yet proven (Task 02.5) |
| Ollama follows `response_format` json_schema with `llama3.2:3b` | local | Not yet proven (Task 02.4) |
| A second deployment `chat-nano` (gpt-5.4-nano) can be added and evaluated next to `chat` | payg | Not yet proven (Task 01.5) |
| Semantic ranker works on the AI Search Free tier (Learn and the pricing page disagree) | free | Not yet proven (Task 05.5) |
| Search explorer steps in Tasks 03.6 and 05.5 match the current portal | free | Not yet proven |
| A local embedding model (`nomic-embed-text`) scores paraphrases higher than the stub in `try_search.py similar` | local | Not yet proven (Task 03.1) |

## 4. The deployment test

For a maintainer with a subscription. **Do the steps in order and stop at the first failure.** Write each result, with the date and the key line of output, into section 3. Prices are for East US, December 2026.

| Step | What it proves | Time | Cost if removed the same day |
|---|---|---|---|
| 1. CI is green | Everything that needs no Azure | 15 min | 0 |
| 2. `payg` from the laptop | The main path of the kit | 45 min | under 1 USD |
| 3. Change nothing, deploy again | A second deployment does not break the app | 10 min | 0 |
| 4. Tear down | Nothing is left | 15 min | 0 |
| 5. `secure` | Private network | 90 min | about 1 USD for a few hours |
| 6. Deploy test workflow with OIDC | Deployment without a laptop and without passwords | 45 min | under 1 USD |

Steps 1 to 4 are the minimum. Steps 5 and 6 can wait for another day.

### Step 1: CI

Push the branch and open the pull request. All jobs must be green. Record the run URL in section 2.

### Step 2: payg from the laptop

1. Install azd 1.40.0 or later (`winget install microsoft.azd`) and check with `azd version`. PowerShell 7 is not needed: azd uses Windows PowerShell when it is missing (read in the azd 1.40.0 source, not tried).
2. `azd auth login`
3. `azd env new fh-test`, then choose the subscription and `eastus`.
4. `azd env set DEPLOYMENT_PROFILE payg`
5. If the subscription already has a Free search service: `azd env set AZURE_SEARCH_SKU basic`.
6. `azd up`. Record the time and any error. If the model fails on quota or version, record the exact text, then try `azd env set AZURE_AI_CHAT_MODEL gpt-5.4-nano` and `azd up` again.
7. The output says "Indexed 9 documents as N chunks".
8. Open the address from `azd env get-value SERVICE_API_URI`. Ask the three suggested questions. Each answer names a source. `/health` shows `"llm_provider": "azure"`.
9. `python scripts/run_eval.py --profile payg`. Keep the result file from `eval/results/`.
10. Portal, Application Insights, Transaction search: open one `/api/chat` request. It has separate steps for search and model.
11. Portal, Cost Management, Budgets: `budget-fh-test` exists.
12. While it runs, if there is time: Task 05.5 (semantic ranker on the Free tier), Task 06.5 (agent with a real model) and Task 09.4 (Prompt Shields).

### Step 3: Deploy again

`azd provision`, then reload the address. It must still be Fernhollow Assist and not a hello-world page.

### Step 4: Tear down

`azd down --force --purge`. In the portal, the resource group `rg-fh-test` is gone, and the Foundry portal does not list the account under deleted resources.

### Step 5: secure

As step 2, with a new environment and `DEPLOYMENT_PROFILE secure`. Extra checks: the app answers; `python scripts/run_eval.py --profile payg` from the laptop fails, and the message names the network (record its exact text); the app log shows "Indexed ... chunks on startup". Remove it the same day (about 4 USD a day).

### Step 6: Deploy test workflow

Follow [maintainers/deploy-test-setup.md](deploy-test-setup.md), then Actions, **Deploy test**, Run workflow, `payg`. Approve it. It must end green, with the teardown step.

### Other paths, when somebody needs them

- **free:** `azd env new fh-free`, `azd env set DEPLOYMENT_PROFILE free`, `azd provision`, then `python scripts/run_local.py --mode free` with Ollama running. `azd deploy` must stop with a clear message.
- **Bring your own resources:** during step 2, copy `.env.example` to `.env`, set the two endpoints from `azd env get-values`, `LLM_PROVIDER=azure`, `SEARCH_PROVIDER=azure` and `AZURE_SEARCH_INDEX=fernhollow-byo`. Then `python scripts/run_eval.py --profile env --ingest --label byo` writes a result file.
- **full:** `azd up` with `DEPLOYMENT_PROFILE full`; 2 search replicas and 1 warm app replica in the portal; remove it within the hour.
- **local:** `docker compose up -d --build`, ask a question, then `python scripts/run_eval.py --profile local`.

## 5. Where it will most likely fail

Based on what could not be checked without Azure:

1. **Bicep that compiles and still fails:** conditional outputs with `!`, `union()` on model properties, an empty list of budget emails, the scope of `existing-roles` in another resource group.
2. **Model version:** it is left empty to get the default. If Azure wants one, set `AZURE_AI_CHAT_MODEL_VERSION`.
3. **Search Free without keys:** if the Free tier rejects `disableLocalAuth`, use Basic and record it.
4. **Token scope:** on error 401 from Foundry, try `AZURE_AI_TOKEN_SCOPE=https://cognitiveservices.azure.com/.default` as an app setting, and record which one works.
5. **Error 403 right after the deployment:** new roles need some minutes. The hook retries for 3 minutes; if that is not enough, run `azd hooks run postprovision` after 5 minutes.
6. **Error 403 that stays:** since 2026-12-25 the app has one role fewer on Foundry. If the app cannot call the model, this is the first thing to check (`infra/modules/roles.bicep`).
7. **No .NET deployment yet:** `azure.yaml` deploys the Python API only (ADR 0009, step 2).
