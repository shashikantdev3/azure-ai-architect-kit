# ADR 0010: Build .NET agents with Microsoft Agent Framework, not Semantic Kernel

- **Status:** Accepted (nothing built yet; this sets the direction for modules 06 to 08)
- **Date:** 2026-12-04

## Context

Modules 06 to 08 add tools, agents and multi-agent flows. The .NET twin ([ADR 0009](0009-dotnet-twin-of-the-reference-app.md)) will need an agent library. Microsoft has two: Semantic Kernel and Microsoft Agent Framework.

Facts checked on 2026-12-04:

- Learn's Agent Framework overview says: "The Agent Framework is the direct successor, created by the same teams." ([Agent Framework overview](https://learn.microsoft.com/agent-framework/overview/agent-framework-overview), 2026-10-23).
- Learn has a migration guide from Semantic Kernel to Agent Framework ([Migration guide](https://learn.microsoft.com/agent-framework/migration-guide/from-semantic-kernel/), updated 2026-11-17). We found no Learn sentence that says "use Agent Framework for every new project"; the recommendation below is ours, based on "successor" and the migration guide.
- The core package `Microsoft.Agents.AI` is stable at 1.28.0 on NuGet. The Foundry connector in the overview's install line, `Microsoft.Agents.AI.Foundry`, is installed with `--prerelease`.
- The Agent Framework 1.0 release and "Semantic Kernel gets critical fixes; most new features go to Agent Framework" are recorded, with their sources, in [research-notes.md](../../research-notes.md#4-agents-mcp-and-a2a).
- Semantic Kernel is still released (`Microsoft.SemanticKernel` 1.82.0 on NuGet, November 2026). Its Learn overview was last updated in 2024 and does not state a support or maintenance status.
- Not yet checked on Learn: whether an Agent Framework agent can take any `Microsoft.Extensions.AI` `IChatClient`. If it can, the twin's chat clients (stub, Azure, local) plug straight in.

## Decision

Use Microsoft Agent Framework for agents in the .NET twin, starting in module 06. Do not add Semantic Kernel. Do not build agents in phase 1.

## Consequences

- One agent library for both languages: ADR 0003 already names Agent Framework for the Python side of modules 06 to 08.
- If agents accept an `IChatClient` (to confirm), the stub keeps working in CI with no Azure account.
- Modules 06 to 08 were written in Python first (2026-12-25); .NET agents are still open. Before they are built, re-check on Learn which Agent Framework packages are stable, especially the Foundry connector, and record the dates in [research-notes.md](../../research-notes.md).
- Teams with existing Semantic Kernel code can follow the migration guide; this kit does not teach Semantic Kernel.
