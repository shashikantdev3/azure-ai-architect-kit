# Threat model: baseline

Method: STRIDE on the data flows in the [container diagram](README.md), plus AI-specific risks from the [OWASP Top 10 for LLM applications](https://genai.owasp.org/top-10-for-llm-applications-2026/). Reviewed 2026-12-03, updated 2026-12-25. The numbers follow the **2026** edition of the list; the 2025 edition used other numbers.

## Assets

- The Fernhollow documents (in a real company: internal and possibly confidential).
- The model deployments (cost: someone else's traffic costs you money).
- The app's managed identity (what it can reach).
- User trust: people may act on answers about safety steps.

## Trust boundaries

1. Internet to the API (public HTTPS ingress, no sign-in in the baseline).
2. API to Foundry and Search (Entra ID tokens; private network in `secure`).
3. Document authors to the index (ingestion with a person's identity).

## STRIDE

| Threat | Where | Baseline control | Residual risk and next step |
|---|---|---|---|
| **Spoofing**: anyone can call the API | Boundary 1 | None: the demo has no user sign-in | **High** for real data. Add Entra ID sign-in (Container Apps built-in auth) in module 11 |
| **Tampering**: someone changes indexed content | Boundary 3 | Only the deployer and (in `secure`) the app have write roles | Medium. Separate ingestion identity; review document changes |
| **Repudiation**: no record of who asked what | API | App Insights request logs, no user identity | Medium. Log user ID once sign-in exists; module 10 |
| **Information disclosure**: answers reveal documents a user should not see | API + Search | All users see all documents | **High** for real data. Security trimming with document ACLs (agentic retrieval supports this); module 05/11 |
| **Information disclosure**: keys leak | Code, config | No keys exist; local auth off; secret scan in CI | Low |
| **Denial of service / cost**: flood of requests burns tokens | Boundary 1 | Max 2 replicas, 30K TPM quota caps spend; budget alert | Medium. Rate limit per user in API Management; module 12 |
| **Elevation of privilege**: app identity used for more than its job | Boundary 2 | Reader-only roles (except `secure` ingestion) | Low to medium. Module 11 removes the exception |

## AI-specific risks

| Risk (OWASP LLM 2026) | Baseline control | Next step |
|---|---|---|
| LLM01 Prompt injection (direct) | System prompt rules; questions capped at 2,000 characters | Prompt Shields in the API; red team run (module 09) |
| LLM01 Prompt injection (indirect, from documents) | Sources marked as data in the prompt | Document attack detection; review ingestion sources |
| LLM02 Sensitive information disclosure | Synthetic data only | Security trimming; PII detection at ingestion |
| LLM03 Excessive agency | No tools in the deployed app. The agent of module 06 can only read, and the visit plan of module 07 needs a person's approval | Approval in the web page (C07.2) |
| LLM07 Misinformation (wrong safety advice) | Answer only from sources, citations shown, "I don't know" path, safety rule in prompt | Groundedness evaluation and a safety test set (module 09) |
| LLM06 Unbounded consumption | Quota, replicas, budget | Token limits per caller in the AI gateway (module 12) |

## Summary for a design review

The baseline is safe **for synthetic data in a demo**. Before real documents: add user sign-in, security trimming, Prompt Shields, and per-user rate limits. These are the first four things an interviewer will ask about.
