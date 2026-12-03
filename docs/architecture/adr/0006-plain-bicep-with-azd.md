# ADR 0006: Plain Bicep modules deployed with azd

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

We need one-command deploy and teardown, readable infrastructure code for learners, and something CI can validate without Azure credentials.

## Options

| Option | For | Against |
|---|---|---|
| **azd + plain Bicep modules** | `azd up` / `azd down --purge`; hooks; Bicep compiles offline in CI; every resource is visible | We own the resource definitions |
| azd + Azure Verified Modules (AVM) | Microsoft-maintained, WAF defaults, used by solution accelerators | Many parameters hide what each resource does; harder to teach from |
| Terraform | Multi-cloud, popular | Learners must handle state; azd support is less common in Azure AI samples |

## Decision

Plain Bicep in small modules under `infra/modules/`, one per concern, deployed with azd. Subscription-scope `main.bicep` creates the resource group.

## Consequences

- Each module is short enough to read in a few minutes.
- We must keep API versions current ourselves. Swapping a module for its AVM version is a challenge in module 13, and a good interview talking point ("when would you use AVM?").
- Terraform is out of scope for the baseline; a Terraform port is a welcome alternative implementation.
