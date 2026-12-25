# High availability and disaster recovery (HA/DR) note

## What the baseline does

The baseline is built for learning and cost, not uptime. It runs in **one region** with no redundancy:

| Component | Baseline | Failure impact |
|---|---|---|
| Container Apps | 0 to 2 replicas, one region, not zone-redundant | App down if the region or environment fails |
| AI Search | Free or Basic, 1 replica | Search down during service incidents; Free has no SLA |
| Foundry models | Global Standard deployments | Traffic is routed globally by Azure, but quota is per deployment; 429 errors under load |
| Index content | Rebuilt from `data/docs` in minutes | Low: the source of truth is in Git |

**What it can promise:** nothing as a whole with the Free tier of Search, which has no SLA. With Basic and 2 replicas, the three services in a row give at most 99.95% x 99.9% x 99.9% = **99.75%**, about 108 minutes in 30 days (SLA document of 1 December 2026; [module 15](../../modules/15-architecture-practice/README.md) shows the calculation).

**Recovery today:** redeploy with `azd up` in the other supported region and re-run ingestion. Recovery time objective (RTO) about 30 minutes, an estimate that nobody has tested yet; recovery point objective (RPO) zero for documents (they live in Git), and conversations are not stored.

## What a production version would add

| Need | Design |
|---|---|
| The API survives the loss of one building (zone) | Container Apps environment with zone redundancy; min replicas 2. Zones can only be chosen when the environment is created, and need your own virtual network |
| Search SLA | Basic or higher with at least 2 replicas (read SLA) or 3 (read and write) |
| Model resilience | Two deployments (or two regions) behind API Management with load balancing and circuit breaking (module 12); Provisioned Throughput (PTU) for predictable latency at steady high volume |
| Regional disaster | Active-passive second region, deployed from the same Bicep; Front Door with health probes; re-index on failover |
| Data stored by the app | If chat history is added (module 14): Cosmos DB with multi-region replication |

## How to choose (interview answer)

Start from the business: how long can technicians live without the assistant? If the answer is "a few hours, they have the PDF manuals", single region plus a tested redeploy runbook is the right, cheap answer. If the assistant becomes part of a safety-critical workflow, invest in zone redundancy first, then a second region. Module 15 practises this trade-off.
