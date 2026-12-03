# ADR 0008: Bring your own resources, and no artificial caps

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Learners arrive with very different resources: nothing, a free account, a pay-as-you-go subscription, Visual Studio credit, a team or enterprise subscription, or existing Foundry and AI Search resources that already have quota and governance. A kit that always creates new resources wastes quota, duplicates governed services, and locks people into one funding model. A kit that hard-codes small sizes blocks people who want to test production-like settings.

## Decision

- **Bring your own:** any Azure profile can use an existing model endpoint (`AZURE_EXISTING_OPENAI_ENDPOINT` plus deployment names) and/or an existing search service (`AZURE_EXISTING_SEARCH_ENDPOINT`). The template then skips creating them.
- **Roles on existing resources are opt-in:** the template assigns roles there only when you give the resource ID, through a module deployed into that resource's group. Otherwise it prints the app identity ID for the owner. We never fall back to keys.
- **Without azd:** a `.env` file (`run_local.py --mode env`) lets the app and the eval use any combination of providers on your machine.
- **Caps are defaults, not limits:** search tier, replicas and partitions; app replicas, CPU and memory; log cap; budget amount and on/off; model deployment type (including provisioned throughput) and capacity are all parameters. A `full` profile sets production-sized defaults.

## Consequences

- One template serves every path, and the per-module support table ([choose-your-setup.md](../../choose-your-setup.md)) stays honest.
- More parameters to document and test. Profile defaults are computed in one place in `main.bicep`.
- The `secure` profile only creates private endpoints for new resources. Existing resources keep their own network settings; the preprovision hook warns about this.
- An existing index built with a different embedding size will not match; `EMBEDDING_DIMENSIONS` and `AZURE_SEARCH_INDEX` handle it.
