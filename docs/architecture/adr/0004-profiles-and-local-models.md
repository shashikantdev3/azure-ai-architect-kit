# ADR 0004: One template with profiles; Ollama for the local path

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Learners have very different access: some have no Azure at all, some have a free account, most will have a pay-as-you-go subscription, and a few need to practise private networking. Microsoft's docs (checked 3 Dec 2026) say model deployment needs a paid subscription with a valid payment method, and GitHub Models was retired on 30 July 2026.

## Decision

- One Bicep template with `deploymentProfile` = `free`, `payg` or `secure`, set with `azd env set DEPLOYMENT_PROFILE`. Resources are switched with Bicep conditions, not separate parameter files.
- `free` deploys only free-tier services and no models. The API runs on the learner's machine with a local model.
- Two machine-only modes: `stub` (fake model, no downloads) and `local` (Docker Compose with Ollama and Qdrant).
- For local models we use **Ollama** in Docker. Foundry Local is documented as an option for Windows and macOS, but it has no documented container image or Linux CLI, so it cannot be the Docker Compose path.

## Consequences

- Everyone can do the concept modules for free; paid features are clearly labelled.
- The `free` profile is a hybrid (cloud index, local model), which is itself a useful architecture lesson.
- Local models are slower and weaker, so local eval scores will be lower than Azure scores. Module 01 uses this to teach model selection.
- `azd up` does not fit the `free` profile (there is no app to deploy). The prepackage hook stops with a clear message, and the guide says to use `azd provision`.
