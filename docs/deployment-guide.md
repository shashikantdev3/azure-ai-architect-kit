# Deployment guide

How to run the app in each setup, how to check that it works, and how to remove it. **First time here? Begin with [Start here](https://github.com/shashikantdev3/azure-ai-architect-kit#start-here)** on the front page. This page is for the step after that.

A **profile** is the name of a setup, such as `stub` or `payg`. [Choose your setup](choose-your-setup.md) helps you pick one.

## Step 1: tools

| Tool | Needed for | Install |
|---|---|---|
| Python 3.12 | all profiles | [python.org](https://www.python.org/downloads/release/python-31210/) |
| Git | all | [git-scm.com](https://git-scm.com/) |
| Docker Desktop | `local` | [docker.com](https://www.docker.com/products/docker-desktop/) (on Windows, with WSL 2) |
| Ollama | `free` (or use Docker) | [ollama.com](https://ollama.com/) |
| Azure Developer CLI (azd) 1.40+ | `free`, `payg`, `secure` | Windows: `winget install microsoft.azd`; macOS: `brew install azure/azd/azd`; Linux: [Microsoft's install page](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd) |

azd brings its own Bicep. You do **not** need Docker for `payg` or `secure`: the image is built in Azure Container Registry.

Did you start the app with `python scripts/start.py`? Then the kit and its packages are ready. Open a terminal in the kit's folder and switch on the environment:

```powershell
.venv\Scripts\activate
```

On a Mac or Linux: `source .venv/bin/activate`. If Windows says that running scripts is disabled, see [troubleshooting](troubleshooting.md#on-your-computer).

<details>
<summary>The same by hand, without the start script</summary>

```bash
git clone https://github.com/shashikantdev3/azure-ai-architect-kit.git
cd azure-ai-architect-kit
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install --only-binary :all: -r requirements-dev.txt
```

</details>

## Step 2: Azure access (free, payg, secure)

- **Subscription role:** Owner, or Contributor plus Role Based Access Control Administrator (the template creates role assignments).
- **Model quota (payg, secure):** your subscription needs Global Standard quota for `gpt-5.4-mini` and `text-embedding-3-small` in your region. Check in the Foundry portal under Quotas. Credit-based and trial subscriptions may have none. If you already have model deployments somewhere, bring them instead ([choose-your-setup.md](choose-your-setup.md#bring-your-own-resources-step-by-step)).
- **Region:** `eastus` or `swedencentral`.

```bash
azd auth login
```

---

## Profile: stub (no Azure, no AI model)

```bash
python scripts/run_local.py --mode stub
```

Open <http://localhost:8000>. The "model" copies matching sentences from the documents. So it shows that all parts work together. It does not show how good a real model is.

**Check:** ask "What is the wind speed limit for climbing the tower?" The answer mentions 15 m/s and cites `climbing-and-weather-limits.md`.

## Profile: local (Docker, no Azure)

```bash
docker compose up -d --build
docker compose logs -f api        # wait for "Application startup complete"
```

The first start downloads about 3 GB of models. Open <http://localhost:8000>.

**Check:** `curl http://localhost:8000/health` shows `"profile": "local"`, then ask a question in the page.

**Remove:** `docker compose down -v` (the `-v` also deletes the downloaded models and the index).

## Profile: free (Azure free tier + local model)

1. Start a local model: either `docker compose up -d ollama ollama-pull`, or install Ollama and run `ollama pull llama3.2:3b` and `ollama pull nomic-embed-text`.
2. Provision the free-tier Azure resources:

   ```bash
   azd env new fernhollow-free
   azd env set DEPLOYMENT_PROFILE free
   azd provision
   ```

3. Run the API on your machine. It signs in to AI Search with your azd login and builds the index on first start:

   ```bash
   python scripts/run_local.py --mode free
   ```

**Check:** open <http://localhost:8000> and ask a question. In the Azure portal, your search service shows the `fernhollow-docs` index with documents.

**Remove:** `azd down --force --purge`.

Why not `azd up`? There is no app to deploy in Azure for this profile, so `azd deploy` stops with a message. See [ADR 0004](architecture/adr/0004-profiles-and-local-models.md).

## Profile: payg (everything in Azure)

```bash
azd env new fernhollow-dev
azd env set DEPLOYMENT_PROFILE payg
azd env set ALERT_EMAIL you@example.com     # optional
azd up
```

What happens:

1. **preprovision** checks the profile and region and prints the expected cost.
2. **provision** creates the resource group and resources (about 5 to 10 minutes).
3. **postprovision** builds the search index from `data/docs` with your sign-in. New role assignments can take a few minutes, so it retries.
4. **deploy** builds the image in Azure Container Registry and updates the Container App.

**Check:**

```bash
azd env get-value SERVICE_API_URI
curl "$(azd env get-value SERVICE_API_URI)/health"
```

Open the URL and ask a question. Then run the real-model evaluation from your machine:

```bash
python scripts/run_eval.py --profile payg
```

**Remove:** `azd down --force --purge`.

## Profile: secure (private networking, fixed cost)

```bash
azd env new fernhollow-secure
azd env set DEPLOYMENT_PROFILE secure
azd up
```

Search and Foundry have public access turned off and are reached through private endpoints from the Container Apps VNet. Your machine cannot reach Search, so the app builds the index on its first start (watch the app logs in the portal).

**Check:** the chat page works through the public app URL, while `curl https://<search-name>.search.windows.net` from your machine fails. That failure is the point.

**Remove the same day:** `azd down --force --purge`.

## Profile: full (bigger budgets, production-sized defaults)

```bash
azd env new fernhollow-full
azd env set DEPLOYMENT_PROFILE full
# optional: go bigger or smaller, every size is a setting (docs/profiles.md)
azd env set AZURE_SEARCH_SKU standard
azd env set APP_MAX_REPLICAS 20
azd up
```

**Check:** as for payg; in the portal, the search service shows 2 replicas and the Container App keeps 1 replica running.

**Remove:** `azd down --force --purge` when you no longer need it.

## Bring your own resources (any Azure profile, or no azd at all)

Point the kit at model deployments or a search service you already have. Steps, roles and examples: [choose-your-setup.md](choose-your-setup.md#bring-your-own-resources-step-by-step).

---

## Step 3: teardown, every time

```bash
azd down --force --purge
```

`--purge` permanently deletes soft-deleted Foundry accounts and the Log Analytics workspace, so nothing keeps billing and you can redeploy with the same names. The predown hook lists what it does not remove. Check Cost analysis in the portal the next day.

Problems? See [troubleshooting.md](troubleshooting.md).
