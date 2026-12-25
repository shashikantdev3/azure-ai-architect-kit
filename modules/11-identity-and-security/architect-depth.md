# Module 11, architect depth: Identity and security architecture

For your second visit, after the tasks in [module 11](README.md). You need this page when you design such a system for real users, or before an interview.

**Signing users in.** Container Apps has built-in sign-in. You switch it on, and every request must carry an Entra sign-in before it reaches your code ([authentication in Container Apps](https://learn.microsoft.com/azure/container-apps/authentication), page dated 2026-12-01). Three things it does not do for you:

- By default **everyone in your tenant** may sign in. Turn on "assignment required" to limit it.
- It proves who somebody is. Your code still checks the role, as in Task 11.1.
- It does not know which documents a person may read. That is a filter in the search query.

**Which roles to give.** Choose the narrowest one, on the smallest scope:

| The program must | Role |
|---|---|
| call a model through `/openai/v1` | Cognitive Services OpenAI User |
| use Foundry projects and agents | Foundry User (older name: Azure AI User) |
| query an index | Search Index Data Reader |
| load documents | Search Index Data Contributor |
| read secrets | Key Vault Secrets User |
| pull images | AcrPull |

A new role can take ten minutes to work. When you see a 403 right after a deployment, wait and try again before you change anything.

**Three groups of settings for "private".** Private endpoints close the road. A **network security perimeter** is newer: you draw a line around several services and say what may cross it, with no DNS work. It is generally available for Search, Storage, Key Vault, Azure Monitor and Foundry, among others ([concepts](https://learn.microsoft.com/azure/private-link/network-security-perimeter-concepts), page dated 2026-11-11). A **service endpoint** is the older way: the traffic still goes to the public address of the service. Microsoft recommends private endpoints over it.

**DNS is where private networks break.** Foundry needs **three** private zones, and one missing zone gives errors that look random. Use one zone per service name for the whole organisation, linked to all networks. Two teams that each create the same zone will hide each other's services, as in the last test of Task 11.1. Names per service: [private endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns), page dated 2026-11-25.

**Rules on private endpoints are ignored by default.** An NSG on that subnet does nothing until you set `privateEndpointNetworkPolicies`. See `infra/modules/network.bicep`.

**Decide on day one.** Some choices cannot be changed later: the network of a Container Apps environment, its zone redundancy, and the virtual network for Foundry agents. Changing your mind means building it again.

**What stands in front of the app.**

| Situation | Choose | Base price a month, East US |
|---|---|---|
| Users in many regions, app has no public address | Azure Front Door Premium | about 330 USD |
| One region, traffic must enter through your network | Application Gateway with WAF, version 2 | about 263 USD |
| Limits per team, keys, choice of model | API Management, next to one of the above (module 12) | module 12 |
| Only approved internet addresses for outgoing traffic | Azure Firewall | about 288 USD and up |
| One fixed address for outgoing traffic | NAT Gateway | about 33 USD |

A **web application firewall** (WAF) stops known web attacks. It does not understand a prompt, so it does not replace the shield from module 09.

**Secrets that remain.** Some partner systems only accept a key. Put it in **Azure Key Vault**, let the app read it with its managed identity, and rotate it. New vaults use roles by default only with recent API versions, so set it explicitly.

**Rules for many teams.** **Azure Policy** checks every deployment. Built-in policies can refuse services with keys enabled, public network access, or models that are not on your list ([AI policies](https://learn.microsoft.com/azure/ai-services/policy-reference), page dated 2026-12-16). Start with "audit", read the results, then switch to "deny". **Microsoft Defender for Cloud** can watch prompts for attacks, at 0.0008 USD for 1,000 tokens.

**Not deployed by this kit:** user sign-in, Front Door, Application Gateway, WAF, Azure Firewall, NAT Gateway, Key Vault, Azure Policy, Defender for Cloud, Microsoft Purview, Azure Bastion (safe remote access to machines in a private network), and VPN or ExpressRoute (connection to an office). The container registry stays public but needs an Entra sign-in; a private one needs the Premium tier at about 50 USD a month.

## Interview questions

1. A colleague asks for the API key of the model for a new app. What do you answer?
2. An app inside the network cannot reach a service that has a private endpoint. How do you find the cause?
3. When is a private network worth its price for an AI app?
4. How does the assistant avoid showing a document to somebody who may not read it?

<details>
<summary>Model answers</summary>

1. There is no key, on purpose. The app gets a managed identity with the role Cognitive Services OpenAI User on that one resource. Nothing can leak, access can be removed in one place, and the log shows which app called. If a tool can only use keys, I put the key in Key Vault, limit who can read it, and plan to replace the tool.
2. I start with the name. From inside the network I look up the address: is it private or public? Public means that the zone is missing, not linked, or has no record. If it is private, I check the port and the network rules, then the approval state of the endpoint. If I get an HTTP error, the network works, and I look at identity and roles.
3. When the data or a regulation demands it, or when company policy forbids public endpoints. It costs money every month, slows down development and needs DNS skills. For public or synthetic data, Entra sign-in with keys switched off is a reasonable start. I decide early, because several settings cannot be added later.
4. The rights must apply before the model sees any text. Each chunk carries the groups that may read it, and the search filters on the groups of the signed-in user. Filtering the finished answer is too late. I test it with two users and one restricted document, in every release.

</details>

## Exam skills

AZ-305 (identity, governance and network design), AI-103 (secure AI solutions), SC-900 for the basics.
