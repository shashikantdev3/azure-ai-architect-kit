# Module 15: Architecture practice (Planned)

> **Status: Planned.** This page is the outline. Tasks and challenges are not written yet, so nothing here is checked by CI or tested. Ideas and corrections are welcome: open an issue with the **New task, challenge or module idea** template.

**You will build:** a Well-Architected review, HA/DR design and ADR set for Fernhollow Assist (core), and, in the enterprise extension, the design and business case for a shared AI platform used by many teams.
**Time:** about 6 hours (core) plus about 10 hours (enterprise extension). **Cost:** Local for almost everything; one optional Pay-as-you-go lab. **Week:** 11 (core); the extension feeds the Principal [capstone](../../docs/capstone.md).
**Certifications:** AZ-305 (design infrastructure, data, identity and business continuity), AB-100 (architect agentic AI business solutions).

## Core module (planned)

1. **Well-Architected review** of Fernhollow Assist against the five pillars and the AI workload guidance, extending [docs/architecture/waf-review.md](../../docs/architecture/waf-review.md).
2. **Landing zone basics:** where Fernhollow would sit in an Azure landing zone (subscriptions, management groups, policy, hub networking).
3. **HA/DR:** turn [docs/architecture/ha-dr.md](../../docs/architecture/ha-dr.md) into tested targets: RTO and RPO, a second region, model and search failover, an index rebuild runbook.
4. **ADR practice:** review the kit's eight ADRs, supersede one with a better decision, and write one for "AKS or Container Apps at 50 services".
5. **Cost model at scale:** 50,000 users, with sources and dates.

## Enterprise AI platform extension (planned, Principal level)

The core module looks at one solution. The extension looks at **many teams** and asks what a principal AI architect must decide, own and defend. Each part ends with a written deliverable that goes into the Principal capstone. Role expectations: [docs/role-levels.md](../../docs/role-levels.md).

| # | Part | What you will decide | Planned deliverable |
|---|---|---|---|
| E1 | **AI landing zone** | Subscription and management group layout for AI workloads; shared versus per-team Foundry resources; network model (hub and spoke, private endpoints, DNS); policy guardrails (for example "no public model endpoints", "local auth off", allowed regions and deployment types) | Landing zone diagram and an ADR; a list of Azure Policy assignments with reasons |
| E2 | **Shared AI gateway** | API Management as the single door to models and MCP servers: authentication per team, token limits, routing across deployments and regions, fallback from provisioned to pay-as-you-go, semantic caching, logging | Gateway design and policy outline; builds on module 12 |
| E3 | **Multi-team model access** | How a team requests a model, gets quota, and is onboarded; approved model catalogue; per-team isolation of data and logs; what a team can self-serve | An onboarding runbook and a one-page "how to get model access" for teams |
| E4 | **Portfolio governance** | Use-case intake; risk tiers and the review each tier needs (Responsible AI, security, privacy, legal); a model, data and agent inventory; who can say no | Governance process diagram, risk-tier table and an intake form |
| E5 | **FinOps and chargeback** | Showback versus chargeback; cost allocation from gateway token metrics; budgets and alerts per team; pay-as-you-go versus provisioned versus batch; unit cost per business outcome | A chargeback model with numbers for four teams, and a monthly cost report layout |
| E6 | **Model and vendor strategy** | How many model families; version pinning and the retirement calendar; evaluation before any change; multi-vendor and open-weight models; avoiding lock-in through the gateway and contracts | A model strategy one-pager and a retirement runbook (builds on challenge C01.3) |
| E7 | **Build versus buy** | Criteria for Copilot Studio (low-code), pro-code on Foundry, or a SaaS product, per use case; total cost of ownership; skills and support | A decision matrix applied to the four capstone assistants; links to module 16 and the sister low-code repo |
| E8 | **Strategy paper for executives** | Turning the above into a decision: problem in money and risk, options, recommendation, investment, risks, 90-day success measures | A two-page paper and a 10-minute talk (the Principal capstone's executive review) |

### Planned challenges for the extension (all Principal level)

These are ideas, not yet published challenges. They will get full cost labels and "done when" lines when the extension is written.

- Write an Azure Policy initiative for AI workloads and test it against the kit's `secure` profile.
- Build per-team token limits and a token-metrics workbook on the gateway (with module 12).
- Write the model lifecycle and approved-model standard for all teams (see C01.3 and C02.3 for the single-team versions).
- Produce a chargeback report for four teams from real or simulated gateway logs.
- Write the executive strategy paper for the capstone scenario and have it reviewed with the rubric.

### Sources to use when writing it

Check every time-sensitive fact on Learn when the extension is written, and record it in [docs/research-notes.md](../../docs/research-notes.md):

- [Azure Well-Architected Framework: AI workloads](https://learn.microsoft.com/azure/well-architected/ai/)
- [Deployment types and data residency](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
- [Quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)
- [API Management token limit policy](https://learn.microsoft.com/azure/api-management/llm-token-limit-policy)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
