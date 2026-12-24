# Well-Architected review: baseline (payg and secure)

A first-pass review against the five pillars of the [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/), including its [AI workload guidance](https://learn.microsoft.com/azure/well-architected/ai/). Each gap points to the module or challenge that closes it. Reviewed 2026-12-03; update it when a module changes the design.

Rating: **Good** (meets the bar for a production pilot), **Partial**, **Gap**.

## Reliability

| Check | Baseline | Rating | Closed by |
|---|---|---|---|
| Retries on transient model errors (429, 5xx) | Errors map to 429/502 for the caller; no automatic retry | Partial | C04.5 |
| Model capacity limits | 30K tokens per minute per deployment, Global Standard | Partial | Module 12 (gateway, load balancing) |
| Zone redundancy | Not enabled (Search Free/Basic with 1 replica; Container Apps not zone-redundant) | Gap | [ha-dr.md](ha-dr.md), module 15 |
| Health endpoint | `/health` exists; no Container Apps probes configured yet | Partial | C00.4 |
| Health endpoint | Liveness and readiness probe `/health` on port 8000 after the real API image exists; omitted for the initial port-80 placeholder | Good | C00.4 |
| Index can be rebuilt | Yes, from `data/docs` with one command | Good | |

## Security

| Check | Baseline | Rating | Closed by |
|---|---|---|---|
| No keys | Local auth off on Search and Foundry; managed identity | Good | |
| Least privilege | App reads the index only (except `secure`, see ADR 0005) | Good | Module 11 removes the exception |
| Network isolation | `secure`: private endpoints, public access off on Search and Foundry; app ingress still public | Partial | Module 11 (front door + WAF or internal ingress) |
| Prompt injection | Prompt marks sources as data; no Prompt Shields yet | Partial | Module 09 |
| Content safety | Foundry default guardrails on the model deployment only | Partial | Module 09 |
| Registry exposure | ACR Basic with public access (images are not sensitive here) | Partial | Module 11 (Premium + private endpoint) |
| Secret scanning | gitleaks and a no-keys check in CI | Good | |

## Cost optimization

| Check | Baseline | Rating | Closed by |
|---|---|---|---|
| Scale to zero | Container Apps min replicas 0 | Good | |
| Free tiers where possible | Search Free, Container Apps grant, Log Analytics 5 GB | Good | |
| Log cost cap | Log Analytics daily cap 1 GB | Good | |
| Budget alerts | Resource-group budget, 50/80% actual, 100% forecast | Good | |
| Token cost visibility | Usage returned per call but not recorded | Gap | Module 10 and 12 |
| Teardown | `azd down --force --purge` documented and in CI | Good | |

## Operational excellence

| Check | Baseline | Rating | Closed by |
|---|---|---|---|
| Infrastructure as code | All resources in Bicep, one command | Good | |
| CI on every change | Lint, tests, Bicep build and lint, schema, eval gate, container smoke test | Good | |
| Real deployment test | Manual OIDC workflow with forced teardown | Partial (not yet run) | [verification.md](../verification.md) |
| Evaluation in CI | Stub-model gate only | Partial | Module 13 (real-model gate) |
| Tracing | App Insights via OpenTelemetry auto-instrumentation | Partial | Module 10 (GenAI spans) |

## Performance efficiency

| Check | Baseline | Rating | Closed by |
|---|---|---|---|
| Latency budget | Not defined | Gap | C04.6 |
| Cold start | Present with min replicas 0 | Partial | Trade-off accepted for cost; C00.4 |
| Retrieval size | Top 4 chunks of up to about 1,200 characters | Good | Module 05 tunes it |
| Caching | None | Gap | Module 12 (semantic cache) |
