# Module 11 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C11.1: Users sign in, and ingestion gets its own identity

**Cost:** Secure | **Difficulty:** Advanced | **Level:** Senior

Close the two weakest points of the `secure` profile.

**Done when:**

- Nobody can call `/api/chat` without an Entra sign-in; `/health` stays open.
- Only assigned users can sign in, and the app checks a role itself. Tests cover a missing, a broken and a wrong role.
- A separate Container Apps job with its own identity builds the index. The API identity has Search Index Data Reader and nothing else on Search.
- No role in the design can read an admin key.
- The threat model is updated, and you show the refused calls from a real deployment.

**Hints:** `Microsoft.App/containerApps/authConfigs`; a custom role for creating indexes; the app must not start with an empty index and call itself healthy.

### C11.2: Control what leaves the network

**Cost:** Secure | **Difficulty:** Advanced | **Level:** Senior

Today the app may send data to any address on the internet. Limit it.

**Done when:** an NSG on the app subnet allows only what the app needs and denies the internet; a cold start, an image pull, sign-in and telemetry still work, with evidence; a test from inside shows that an unknown address is refused; you explain what service tags still let through and what Azure Firewall would add at which price.

### C11.3: Block unsafe AI resources with Azure Policy

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Use Azure Policy on one resource group to keep AI resources safe.

**Done when:** Bicep assigns built-in policies that refuse local authentication on AI Services and AI Search and allow only two approved models; a deployment that breaks a rule fails, with the message in the pull request; this kit still deploys; you write down which policy you would run as "audit" first and why.

### C11.4: Network design for ten AI apps

**Cost:** Local | **Difficulty:** Advanced | **Level:** Principal

Fernhollow will run ten AI apps for four departments, two of them for the public. Design the network.

**Done when:** a diagram shows entry points, networks, private endpoints and DNS; it names who owns the DNS zones and how a team gets a record; it compares Front Door with Application Gateway for the public apps and decides; it compares private endpoints with a network security perimeter; the monthly fixed cost is calculated; the three decisions that cannot be changed later are listed.
