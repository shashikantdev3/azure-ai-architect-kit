# Troubleshooting

The first table is about your own computer. The others are about Azure, and the last one about a real model in Docker.

## On your computer

| You see | Why | Do this |
|---|---|---|
| `python` is not recognized, or the Microsoft Store opens | Windows does not find Python | Close the terminal and open a new one. Still there? Run the Python installer again and tick **Add python.exe to PATH** |
| `This kit is tested with Python 3.12` | Another Python version answers first | Install 3.12 as well, then type `py -3.12 scripts/start.py` |
| `can't open file ... start.py` | The terminal is in the wrong folder | Open the terminal in the folder in which you see `README.md`. In a ZIP download, that folder is often inside a second one with the same name |
| `running scripts is disabled on this system` when you type `.venv\Scripts\activate` | Windows blocks PowerShell scripts by default | Type `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and answer `Y`. It allows scripts on your own computer, for your user only. On a computer that your organisation manages, ask first. Without it: open the kit's folder in Explorer, click into the address line, type `cmd` and press Enter. In that window the same commands work |
| `Python cannot find the kit's packages`, or `ModuleNotFoundError` | The kit's environment is not switched on | Type `.venv\Scripts\activate` in the kit's folder. The line then begins with `(.venv)` |
| `Something already uses port 8000` | The app still runs in another window | Press Ctrl+C there, or type `python scripts/start.py --port 8001` |
| The installation stops with `Connection`, `SSL` or `Proxy` | A network that filters downloads from pypi.org | Try another network, or ask who runs yours |
| `No matching distribution found for cryptography` | No ready-made package for this computer | [Computers that need an extra step](supply-chain.md#computers-that-need-an-extra-step) |

## Provisioning

| Symptom | Likely cause | Fix |
|---|---|---|
| `InsufficientQuota` or deployment fails on the chat model | No Global Standard quota for the model in this region | Check quota in the Foundry portal; try `azd env set AZURE_AI_CHAT_MODEL gpt-5.4-nano`; try the other region; or bring an existing endpoint ([choose-your-setup.md](choose-your-setup.md)) |
| Model "deprecated" or not available | Old models are closed to new subscriptions | Use the default `gpt-5.4-mini`; see [research-notes.md](research-notes.md) |
| Search fails: only one free service allowed | Your subscription already has a Free search service | `azd env set AZURE_SEARCH_SKU basic` (about 74 USD a month) or delete the other Free service |
| Search fails in East US 2 | No new search services there right now | Use `eastus` or `swedencentral` |
| Budget fails | Subscription type has no Cost Management budgets, or it is less than 48 hours old | `azd env set ENABLE_BUDGET false` |
| `AuthorizationFailed` on role assignments | You are Contributor only | Ask for Owner, or Role Based Access Control Administrator on the resource group |
| `AuthorizationFailed` on `existing-ai-roles` or `existing-search-roles` | You cannot assign roles on the existing resource | Unset `AZURE_EXISTING_AI_RESOURCE_ID` / `AZURE_EXISTING_SEARCH_RESOURCE_ID` and ask the resource owner to grant the roles in [choose-your-setup.md](choose-your-setup.md#roles-you-need-on-existing-resources) |
| Answers fail with a vector size error on an existing index | `EMBEDDING_DIMENSIONS` does not match the index | Use a new index name (`AZURE_SEARCH_INDEX`) or the matching embedding model |
| `No matching distribution found for cryptography` | Your computer has no ready-made package: Windows with Arm Python, or an Intel Mac | See [computers that need an extra step](supply-chain.md#computers-that-need-an-extra-step). If resources already exist, remove them with `azd down --force --purge` |
| Name already exists after a teardown | Soft-deleted resource still holds the name | Always use `azd down --force --purge`; or pick a new environment name |

## After provisioning

| Symptom | Likely cause | Fix |
|---|---|---|
| postprovision: 403 from Search or Foundry | New role assignments still applying | Wait 5 minutes, then `azd hooks run postprovision` |
| App URL shows a hello-world page | Deploy did not run or failed | `azd deploy` |
| `/api/chat` returns 502 | The app cannot reach the model | In the portal, check the Container App logs; check the app identity has Foundry User and Cognitive Services OpenAI User |
| `/api/chat` returns 429 | Model capacity reached | Wait, or raise `AZURE_AI_CHAT_CAPACITY` within your quota |
| Every answer is "I don't know" | Index empty, or `MIN_RETRIEVAL_SCORE` too high | Check the index document count in the portal; unset `MIN_RETRIEVAL_SCORE` |
| First answer after a pause is slow | Container Apps scaled to zero | Expected; see ADR 0001 |

## A real model in Docker

| Symptom | Likely cause | Fix |
|---|---|---|
| `Connection refused` on port 11434 | Ollama not running | `docker compose up -d ollama` or start the Ollama app |
| Model not found in Ollama | Model not pulled | `ollama pull llama3.2:3b` and `ollama pull nomic-embed-text` |
| Qdrant error about vector size | Index built with another embedding model | `docker compose down -v` and start again |
| Very slow answers | CPU-only laptop | Expected for local models; try a smaller model such as `qwen2.5:1.5b` |
| `free` mode: 401 or 403 from Search | Not signed in, or roles missing | `azd auth login`; check you ran `azd provision` with your own account |
