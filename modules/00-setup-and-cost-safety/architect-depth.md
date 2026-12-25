# Module 00, architect depth: Setup and cost safety

For your second visit, after the tasks in [module 00](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

- **Everything in Azure comes from `infra/` (Bicep).** Nobody clicks a resource together in the portal. So you can build the same environment again, and the deletion finds everything.
- **azd connects the parts.** `azure.yaml` names the service (`api`), where its code is, how to build it (remote build in Azure Container Registry, so no local Docker), and the **hooks** that run before and after provisioning. Bicep outputs become environment values in `.azure/<env>/.env`, which hooks and local runs read.
- **All profiles use the same code.** One Bicep template has conditions: `free` skips models and the app, `secure` adds a VNet and private endpoints. Read [ADR 0004](../../docs/architecture/adr/0004-profiles-and-local-models.md).
- **Cost controls are layered:** small model capacity, max 2 replicas, a 1 GB/day log cap, a budget with alerts, and teardown. A budget alone stops nothing. These are safe defaults, not limits: the `full` profile and the settings in [profiles.md](../../docs/profiles.md#sizes-and-caps) raise or remove every one of them, including provisioned throughput (PTU) for the chat model.
- **Bring your own beats duplicate:** in a real organisation you usually reuse a shared, governed model endpoint and search service rather than creating new ones. The kit supports that with `AZURE_EXISTING_*` settings or a `.env` file, and grants roles on existing resources only when you give their resource IDs.
- **The free reality (Dec 2026):** a free account cannot deploy Foundry models; old cheap models are deprecated for new subscriptions; one free AI Search service per subscription. Sources: [research notes](../../docs/research-notes.md).
- **Identity from day one:** keys are off on Search and Foundry. Everything signs in with Entra ID. See [ADR 0005](../../docs/architecture/adr/0005-identity-only-no-keys.md).

## Interview questions

1. How do you stop a training or dev environment from running up a large bill?
2. Why turn off API keys on Azure AI services, and what replaces them?
3. What does `azd down --purge` do that deleting the resource group does not?
4. How would you give 20 engineers access to models without each needing quota?

<details>
<summary>Model answers</summary>

1. Layers: small capacity and replica limits in IaC, a budget with alerts (which only warn), tags for cost analysis, scale to zero, and above all automated teardown or expiry. Make teardown one command and make it a habit; for shared subscriptions, add Azure Policy for allowed SKUs and a scheduled clean-up of expired resource groups.
2. Keys are shared secrets that leak through code and logs and bypass role checks. Replace them with Entra ID: managed identities for apps and people's own sign-in, with least-privilege roles such as Search Index Data Reader and Cognitive Services OpenAI User. Set `disableLocalAuth` so keys cannot be used at all.
3. Several Azure AI resources are soft-deleted and keep their name (and sometimes quota) for days. `--purge` deletes them permanently so nothing lingers and you can redeploy with the same names.
4. Run one shared Foundry project with the quota, put API Management in front with a token limit per team, and give each engineer's app identity the Cognitive Services OpenAI User role. This kit supports it with `AZURE_EXISTING_OPENAI_ENDPOINT`; module 12 adds the gateway.

</details>

## Exam skills

AZ-305 (design governance, cost), AI-103 (plan and manage an Azure AI solution).
