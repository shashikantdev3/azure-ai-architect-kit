# Module 15, architect depth: Architecture practice

For your second visit, after the tasks in [module 15](README.md). You need this page when you design such a system for real users, or before an interview.

**What the promises mean.** An **SLA** is a contract: below this number, you get some money back. It is not a forecast and not your promise to users. Figures from the SLA document of 1 December 2026:

| Service | SLA | Only if |
|---|---|---|
| Container Apps | 99.95% | |
| App Service | 99.95%, or 99.99% | 99.99% needs two or more zones |
| AI Search | 99.9% | 2 replicas for reading, 3 for reading and writing. The Free tier has none |
| Foundry models | 99.9% | Not for the Developer tier |
| Cosmos DB | 99.99% to 99.999% | Highest with several regions |
| API Management | 99.95%, or 99.99% | 99.99% needs Premium in two regions. The Developer tier has none |
| Front Door, Key Vault, Event Grid | 99.99% | |

So this kit's `free` and `payg` defaults, with the Free tier of Search, have **no** SLA for the whole. That is right for learning.

**RTO and RPO.** **RTO** is how long you may be down. **RPO** is how much data you may lose, measured in time. For Fernhollow Assist the RPO is easy: the documents are in Git, and nothing else is stored. Once you keep chat history (challenge C14.1), that changes.

**Zones first, regions second.** A region has several separate buildings, called zones. Using two or three of them is cheap and protects against the more likely failures. A second region costs a second copy of nearly everything, and somebody must practise the switch.

| Part | What to know before you promise anything |
|---|---|
| Container Apps | Zones are free and can only be chosen when the environment is **created**. They need your own virtual network and at least 2 replicas |
| AI Search | No copy to another region. Run two services and load both |
| Models | A Global deployment already spreads the load. Add a second deployment behind the gateway (module 12) for your own control |
| Foundry Agent Service | **No built-in disaster recovery.** Lost conversations stay lost. Keep agent definitions in Git and state in your own Cosmos DB ([disaster recovery](https://learn.microsoft.com/azure/foundry/how-to/agent-service-disaster-recovery), page dated 2026-12-16) |

On paper, two regions behind Front Door reach 99.989%, just under 99.99%: Front Door itself promises 99.99%, and it stands in front of both. The formula also assumes that both never fail for the same reason. A bad release or a wrong document fails in both at once.

**Where to run code.** Four services, from least to most work for you:

| Service | In one sentence | Choose it when |
|---|---|---|
| **Azure Functions** | Runs small pieces of code when something happens | Work arrives as events, or now and then |
| **Container Apps** | Runs containers and scales them, down to zero | You have a few services in containers. This kit |
| **App Service** | Runs a web app on servers that you rent by size | A normal web app, always on, simple to run |
| **AKS** (managed Kubernetes) | You run the cluster, with every option | Many services, special network rules, and a team that knows Kubernetes |

Prices to start with, East US, 2026-12-25: App Service B1 about 12 USD a month and a small production size about 53 USD; an AKS cluster with SLA and one small node about 100 USD. Whether AKS pays off at 50 services is challenge C15.1.

**Prompt, RAG or fine-tuning?** Try them in this order.

1. **Better prompt.** Hours of work, no fixed cost.
2. **RAG.** For facts that change or need a source.
3. **Fine-tuning:** training a model further with your own examples. It teaches style, format or a narrow skill. It does **not** teach facts reliably. A fine-tuned OpenAI model costs about 1,241 USD a month just to be available ([cost](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), page dated 2026-11-17), and you train again when the base model retires.

**Rules that Azure enforces.** **Azure Policy** checks resources when they are created or changed. Built-in rules cover this kit's decisions: only approved models, keys off, private access only. Start with **audit**, which only reports, and look at the results for two weeks. Then switch to **deny** ([model policies](https://learn.microsoft.com/azure/foundry/how-to/model-deployment-policy), page dated 2026-12-16).

**Practise failure on Azure.** The drill above is local. **Azure Chaos Studio** does the same with real resources, for example "one zone is gone". Its older part, "experiments", is now called classic; new work uses workspaces and scenarios.

**Reference designs to compare with.** Microsoft publishes three for chat with Foundry: [basic](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/basic-microsoft-foundry-chat), [baseline](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat) and [baseline in a landing zone](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-landing-zone). The first says itself that it is not for production. Compare your drawing with the second: each difference is either a decision or an oversight.

**Not deployed by this kit:** a second region, zones, Front Door, AKS, App Service, Azure Policy assignments, Chaos Studio, fine-tuned models, and a landing zone.

## Practise

### Task 15.5: Where does it live in a large organisation?

**Cost:** Local | **Time:** 30 min

A single project lives in one subscription. A large organisation has hundreds, so it prepares the ground first. That prepared ground is called a **landing zone**: accounts, network, rules and monitoring exist before the first app arrives.

```mermaid
flowchart TB
    root[Fernhollow] --> p[Platform<br/>run by the platform team]
    root --> lz[Landing zones<br/>for apps]
    root --> sb[Sandboxes<br/>for learning]
    p --> p1[Connectivity:<br/>network, firewall, DNS]
    p --> p2[Identity, Security,<br/>Management: logs]
    lz --> corp[Corp:<br/>internal apps]
    lz --> online[Online:<br/>apps on the internet]
    corp --> a[Fernhollow Assist<br/>production subscription]
    corp --> b[Fernhollow Assist<br/>test subscription]
    sb --> c[This kit,<br/>as you use it today]
```

1. The boxes are **management groups**. A rule set on a box holds for everything below it. Where would you put the rule "no model endpoint is open to the internet"?
2. Which parts of the `secure` profile would the platform team own? Look at the network, the DNS zones and the logs.
3. Does AI need its own special landing zone?

<details>
<summary>Answers</summary>

1. On "Corp", or on "Landing zones" when it holds for all apps. Not on "Sandboxes": learning would stop.
2. The hub network, the firewall, the private DNS zones and the central logs. The app team keeps its own subnet, endpoints, app and models. The `secure` profile builds its own network, DNS zones and logs, because it cannot expect a platform team. It has no hub network and no firewall.
3. No. Microsoft says so directly: AI workloads use the same landing zones as other apps ([AI ready](https://learn.microsoft.com/azure/cloud-adoption-framework/scenarios/ai/ready), page dated 2026-10-15).

</details>

**Check it worked:** you can say in one sentence who you would ask for a new private DNS zone.

## Interview questions

1. Management wants 99.99% for the assistant. What do you answer?
2. How do you run an architecture review of a system you do not know?
3. When would you move from Container Apps to AKS?
4. A team wants to fine-tune a model with the manuals, so that it "knows our turbines". What do you say?

<details>
<summary>Model answers</summary>

1. I ask what one hour of downtime costs and what people do meanwhile. Then I show the calculation: three services in a row give 99.75% at best, about 108 minutes a month. Even two regions behind Front Door stay just under 99.99%, and they need two indexes, a tested switch and people on call: roughly double the running cost. For technicians who have the manuals as PDF files, one region with zones and a tested rebuild is usually enough. The decision goes into an ADR with the name of the person who accepts the risk.
2. I start with the purpose and what must never happen. Then I follow one request through the system and draw it. I check the five pillars, but I spend the time where the business risk is. I ask for proof: the last restore, the last incident, the bill. The result is one page with the three most important risks, an owner and a decision for each, and the details in an appendix.
3. For a named need: network policies between many services, special hardware, tools that need the Kubernetes API, or a platform team that already runs clusters. The number of services alone is not enough. I count the cost of people, because upgrades and on-call are the larger part.
4. Fine-tuning teaches how to answer, not reliably what is true. The manuals change, and answers need a source, so RAG fits. I would fine-tune later if the format or style is still wrong after a better prompt, and if the golden set shows a gain that is worth the monthly price.

</details>

## Exam skills

AZ-305 (design infrastructure and business continuity), AB-100 (architect agentic AI business solutions).
