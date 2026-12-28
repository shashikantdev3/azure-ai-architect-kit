# ADR 0005: Managed identity only, keys turned off

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

API keys leak through code, logs and screenshots, and a key bypasses role checks. Interviewers expect an architect to design without them.

## Decision

- Foundry and AI Search are deployed with `disableLocalAuth: true`.
- The API uses a **user-assigned** managed identity (it exists before the app, so roles can be granted first, and it survives app re-creation).
- People use their own Entra ID sign-in (`azd auth login`) through `DefaultAzureCredential`.
- Roles, least privilege:
  - App: Search Index Data Reader; Cognitive Services OpenAI User on the Foundry resource; AcrPull on the registry. (Changed 2026-12-25: the app also had Foundry User, which it never used and which can list keys.)
  - Person running azd: Search Index Data Contributor and Search Service Contributor (to build the index); Foundry User and Cognitive Services OpenAI User.
  - **Exception:** in `secure` the app also gets write roles on Search, because only the app can reach the private index to build it. Moving ingestion to a separate job identity removes this exception (a challenge in module 11).
- No Key Vault in the baseline, because there are no secrets to store. It comes in when a module needs a real secret (for example a third-party API).

## Consequences

- Nothing secret in config or code; CI checks for keys.
- New role assignments take a few minutes to apply, so the postprovision hook retries.
- Two settings still use keys under the hood and are accepted for now: the Container Apps environment reads the Log Analytics shared key at deploy time, and Application Insights uses a connection string (an ingestion key, not a secret that grants read access). Module 10 covers Entra-based telemetry ingestion.
