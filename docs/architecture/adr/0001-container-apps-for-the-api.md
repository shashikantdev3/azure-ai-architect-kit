# ADR 0001: Host the API on Azure Container Apps

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

We need to host a small Python web API plus a chat page. It must scale to zero when idle (cost), work with a managed identity, support VNet integration for the secure profile, and be simple enough for learners to understand.

## Options

| Option | For | Against |
|---|---|---|
| **Azure Container Apps** | Scales to zero; free monthly grant; managed identity; VNet integration; azd support; any container | Less control than Kubernetes |
| Azure Kubernetes Service (AKS) | Full control, any workload, service mesh | Always-on node cost; cluster operations; too much for one API |
| App Service | Simple, mature | No scale to zero on most plans; fixed monthly cost |
| Azure Functions | Event-driven, cheap | Awkward for a chat page and long-running model calls |

## Decision

Use Container Apps on the Consumption workload profile, with a user-assigned managed identity, minimum 0 replicas and maximum 2.

## Consequences

- Idle cost is close to zero, but the first request after idle has a cold start of a few seconds. A challenge covers measuring and reducing it.
- The same container runs locally with Docker, so local and cloud match.
- Revisit AKS when Fernhollow runs many services that need shared networking policy, GPU nodes or a service mesh. Module 15 compares them briefly, and its challenge C15.1 goes into depth.
