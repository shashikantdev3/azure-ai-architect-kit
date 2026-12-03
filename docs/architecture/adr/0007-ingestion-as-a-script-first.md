# ADR 0007: Ingestion as a script first, event-driven later

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

The original plan was an Azure Function that indexes documents when they land in Blob Storage. On the Flex Consumption plan the blob trigger uses Event Grid, and the Event Grid subscription needs the function code to exist first. That makes the first `azd up` a two-step process and adds Storage, a Function app and Event Grid to the baseline cost and to what a learner must understand on day one.

## Decision

The baseline ingests with a Python module (`python -m fernhollow.ingest`) that runs:

- from the postprovision hook on the learner's machine (`payg`), or
- inside the app on startup when the index is empty (`secure`, `local`, `free`).

Event-driven ingestion with Azure Functions is challenge C04.4.

## Consequences

- `azd up` is one step and easy to follow.
- Updating documents means running the ingest command again; there is no automatic re-index.
- The ingest code is shared, so the Function challenge reuses it instead of starting over.
