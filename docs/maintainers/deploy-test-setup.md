# Setting up the Deploy test workflow (OIDC, no secrets)

The `Deploy test` workflow signs in to Azure with OpenID Connect (OIDC): GitHub proves who it is with a short-lived token, and Entra ID trusts that token through a **federated credential**. No client secret is stored anywhere.

Do this once, as a subscription Owner. Allow about 20 minutes.

## 1. Create the Entra app and service principal

Azure portal, Microsoft Entra ID, App registrations, New registration:

- Name: `gh-azure-ai-architect-kit-deploy-test`
- Supported account types: this directory only.

Note the **Application (client) ID** and **Directory (tenant) ID**.

## 2. Add the federated credential

In the app: Certificates & secrets, Federated credentials, Add credential:

- Scenario: **GitHub Actions deploying Azure resources**
- Organization: `shashikantdev3`, Repository: `azure-ai-architect-kit`
- Entity type: **Environment**, name: `azure-deploy-test`
- Name: `deploy-test-env`

## 3. Give it access to the subscription

Subscription, Access control (IAM), Add role assignment, for the app's service principal:

- **Contributor**, and
- **Role Based Access Control Administrator** (the template assigns roles). Add a condition that limits it to these roles if you like: Search Index Data Reader, Search Index Data Contributor, Search Service Contributor, Cognitive Services OpenAI User, Foundry User, AcrPull.

Use a dedicated training subscription, never a production one.

## 4. GitHub environment and variables

Repo Settings, Environments, New environment `azure-deploy-test`:

- Required reviewers: yourself. Every run then waits for your approval.
- Deployment branches: `main` only.

Repo Settings, Secrets and variables, Actions, **Variables** (not secrets; these IDs are not secret):

- `AZURE_CLIENT_ID`: the application (client) ID
- `AZURE_TENANT_ID`: the directory (tenant) ID
- `AZURE_SUBSCRIPTION_ID`: the subscription ID

## 5. Run it

Actions, Deploy test, Run workflow, choose `payg` and `eastus`. Approve the environment. The run provisions, deploys, smoke-tests, runs the real-model eval, uploads results, and always tears down.

If a run fails before teardown, the teardown step still runs. If you ever tick **keep**, you must run `azd down` yourself, or delete the resource group `rg-fh-ci-<run number>` in the portal.

## Alternative

`azd pipeline config --provider github` can create the app, federated credential and variables for you. It sets up a different workflow file (`azure-dev.yml`), so if you use it, delete that file and keep `deploy-test.yml`.
