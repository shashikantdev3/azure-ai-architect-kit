# Module 00 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Challenges

### C00.1: Cost estimate before you deploy

**Cost:** Local | **Difficulty:** Starter | **Level:** Architect

Extend the preprovision hook so it prints a cost estimate table for the chosen profile and settings (search tier, model, capacity), using the numbers in `docs/costs.md`.

**Done when:** `python scripts/hooks/preprovision.py` with `DEPLOYMENT_PROFILE=payg` and with `secure` prints different, correct monthly idle estimates; a unit test covers the calculation.

**Hints:** keep prices in one small data file so they are easy to update; say the date they were checked.

### C00.2: Open in GitHub Codespaces

**Cost:** Local | **Difficulty:** Starter | **Level:** Architect

Add a dev container so a learner can open the repo in Codespaces or VS Code Dev Containers with Python, azd and the Bicep CLI ready.

**Done when:** opening the repo in a dev container and running `python scripts/check.py` passes with the Bicep step not skipped; the README has an "Open in Codespaces" badge.

**Hints:** the azd dev container feature is `ghcr.io/azure/azure-dev/azd`.

### C00.3: Warn about forgotten environments

**Cost:** Free tier | **Difficulty:** Intermediate | **Level:** Senior

Add a scheduled GitHub Actions workflow that lists resource groups tagged `project=azure-ai-architect-kit` older than 24 hours in the training subscription and opens a warning in the workflow summary.

**Done when:** the workflow runs on a schedule and on demand, signs in with OIDC (no secrets), lists old resource groups with their age, and never deletes anything.

**Hints:** add a `createdAt` tag in Bicep, or read resource group creation time from the activity log.

### C00.4: Health probes for the Container App

**Cost:** Pay-as-you-go | **Difficulty:** Starter | **Level:** Architect

Add liveness and readiness probes on `/health` to the Container App in Bicep, without breaking the first provision (which runs a placeholder image on a different port).

**Done when:** after `azd up`, the active revision shows probes configured and healthy; a re-provision still works; you explain in the PR how you handled the placeholder image.

### C00.5: Check model quota before provisioning

**Cost:** Free tier | **Difficulty:** Intermediate | **Level:** Senior

Make the preprovision hook check that the chosen region has enough Global Standard quota for the chat and embedding models, and stop with a helpful message if not.

**Done when:** with too little quota the hook stops before any resource is created and suggests another region or model; with enough quota it passes; the check signs in with Entra ID, not keys.

**Hints:** the Cognitive Services "usages" REST API for a location; the Cognitive Services Usages Reader role.
