# Well-Architected review: baseline (payg and secure)

A first-pass review against the five pillars of the [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/), including its [AI workload guidance](https://learn.microsoft.com/azure/well-architected/ai/). The last column says where the kit explains the gap (module) or where you can close it (challenge, C..). A module alone closes nothing. Reviewed 2026-12-03, updated 2026-12-25; update it when a module changes the design.

Rating: **Good** (good enough for a pilot, judged from the code: nobody has run this kit in Azure yet), **Partial**, **Gap**.

## Reliability

| Check | Baseline | Rating | Where to go on |
|---|---|---|---|
| Retries on transient model errors (429, 5xx) | Up to 3 retries that respect `Retry-After`; then 429 or 502 for the caller. No limit yet for the total waiting time | Partial | C15.2 |
| Model capacity limits | 30K tokens per minute per deployment, Global Standard | Partial | Module 12 (gateway, load balancing) |
| Zone redundancy | Not enabled (Search Free/Basic with 1 replica; Container Apps not zone-redundant) | Gap | [ha-dr.md](ha-dr.md), module 15 |
| Behaviour when a dependency fails | Model busy: clear message. No connection, or search down: a bare error 500. Empty index: "I don't know", with no alarm | Gap | C15.2 (seen with `scripts/failure_drill.py`) |
| Health endpoint | `/health` exists; no Container Apps probes configured yet | Partial | C00.4 |
| Health endpoint | Liveness and readiness probe `/health` on port 8000 after the real API image exists; omitted for the initial port-80 placeholder | Good | C00.4 |
| Index can be rebuilt | Yes, from `data/docs` with one command | Good | |

## Security

| Check | Baseline | Rating | Where to go on |
|---|---|---|---|
| No keys | Local auth off on Search and Foundry; managed identity | Good | |
| Least privilege | App reads the index only (except `secure`, see ADR 0005) | Good | C11.1 removes the exception |
| Network isolation | `secure`: private endpoints, public access off on Search and Foundry; app ingress still public | Partial | Module 11 (a web application firewall in front, or no public address) |
| Prompt injection | Prompt marks sources as data. Prompt Shields only in the module 09 script, not in the API | Partial | Module 09, C09.1 |
| Content safety | Foundry default guardrails on the model deployment only | Partial | Module 09 |
| Registry exposure | ACR Basic with public access (images are not sensitive here) | Partial | Module 11 (Premium + private endpoint) |
| Secret scanning | gitleaks and a no-keys check in CI | Good | |

## Cost optimization

| Check | Baseline | Rating | Where to go on |
|---|---|---|---|
| Scale to zero | Container Apps min replicas 0 | Good | |
| Free tiers where possible | Search Free, Container Apps grant, Log Analytics 5 GB | Good | |
| Log cost cap | Log Analytics daily cap 1 GB | Good | |
| Budget alerts | Resource-group budget, 50/80% actual, 100% forecast | Good | |
| Token cost visibility | Usage returned per call but not recorded | Gap | Module 10 and 12 |
| Teardown | `azd down --force --purge` documented and in CI | Good | |

## Operational excellence

| Check | Baseline | Rating | Where to go on |
|---|---|---|---|
| Infrastructure as code | All resources in Bicep, one command | Good | |
| CI on every change | Lint, tests, Bicep build and lint, schema, eval gate, container smoke test | Good | |
| Real deployment test | Manual OIDC workflow with forced teardown | Partial (not yet run) | [verification.md](../verification.md) |
| Evaluation in CI | Stub-model gate only | Partial | C13.1 (real-model gate) |
| Tracing | App Insights via OpenTelemetry, with own steps for search and model since module 10 | Good, not yet seen in Azure | [verification.md](../verification.md) |

## Performance efficiency

| Check | Baseline | Rating | Where to go on |
|---|---|---|---|
| Latency budget | Not defined | Gap | C04.6 |
| Cold start | Present with min replicas 0 | Partial | Trade-off accepted for cost; C00.4 |
| Retrieval size | Top 4 chunks of about 1,200 characters (default) | Good | Module 05 tunes it |
| Caching | None | Gap | Not planned. Module 12 explains why a cache of answers is risky |
