# Module 12, architect depth: AI gateway and cost control

For your second visit, after the tasks in [module 12](README.md). You need this page when you design such a system for real users, or before an interview.

## What lowers the bill

Prices are for 1 million tokens, Global Standard in East US, checked on 2026-12-25.

| Lever | Effect | The catch |
|---|---|---|
| **Smaller model** | gpt-5.4-mini costs 0.75 in and 4.50 out; gpt-6-luna costs 0.10 and 0.50 | Quality can drop. Run your golden set first |
| **Shorter prompt** | Fewer chunks, shorter instructions | Too few chunks and answers go missing |
| **Prompt caching** | Repeated text at the start costs 10% | Needs at least 1,024 identical tokens at the *beginning*. A date in line one destroys it. Newer models charge for writing to the cache |
| **Batch** | Half price | An answer within 24 hours, not now |
| **Limit on the answer length** | Output is the expensive side | Cut-off answers |
| **Provisioned throughput** (reserved capacity) | Steady speed | About 10,950 USD a month at least, used or not |

The last line is for gpt-5.4-mini: at least 15 units, each 1.00 USD an hour, and one unit handles about 7,900 input tokens a minute.

For an app like this one, model choice comes first and reserved capacity comes last.

## The gateway

**Do you need a gateway at all?** With one app and one team: no. It adds a cost, a hop and something that can fail. You need it when several teams share models, when somebody must see the use per team, or when you want to change a model or region without touching every app. Azure's own metrics show use by model deployment, not by calling team; that gap is the main reason for a gateway.

**Two products with almost the same name.** This confuses everybody:

| | Azure API Management, AI gateway features | Azure AI Gateway |
|---|---|---|
| What it is | A general API gateway with policies for AI | A newer, separate resource only for models, tools and agents |
| Status | Generally available; some features are preview | Generally available since 17 November 2026 |
| Choose it when | You also manage normal APIs, or need full control | You only need models and want less to set up |
| Price known? | Yes | Not completely: we found no official page with the price after the free amount |

Source: [compare the two](https://learn.microsoft.com/azure/ai-gateway/compare-api-management-service), page dated 2026-11-18. The lab uses API Management because its price and policies are documented. In older material you will see policies that start with `azure-openai-`; their present names start with `llm-`.

**Which tier.** The Consumption tier has no token limit policy, so it cannot be an AI gateway.

| Tier | Price in East US | Good for |
|---|---|---|
| Developer | about 48 USD a month, 30 to 40 minutes to create, no SLA | Learning with private networks |
| Basic v2 | about 150 USD a month, minutes to create | This lab, small production without private networks |
| Standard v2 | about 700 USD a month | Production that must reach private endpoints |
| Premium | about 2,800 USD a month | Several regions, 99.99% |

**Limits are not exact.** The gateway only estimates the size of a prompt and of a streamed answer. When several calls arrive at the same moment, a team can go a little over its limit. That is fine for protecting others. It is not a billing system: the invoice differs because of discounts and caching.

**Overbook or not?** If the limits of all teams add up to the capacity, each team's share is safe and much stays unused. If they add up to more, you use the capacity better and accept some refusals at peak times. Decide it, write it down, and look at the numbers every month.

**Who sent the 429?** Three places can: the gateway (your limit), the model (your quota), and a Foundry cost control. Log the source, because each needs a different repair. And retry in **one** place only. Three layers that each try three times turn one question into 27 calls.

**The key is still a secret.** The team's key tells the gateway *who pays*. For access, ask for an Entra token as well (`validate-azure-ad-token`), and check it before the gateway puts its own token on the request.

**Semantic cache: careful.** It returns a stored answer when a new question is similar. It saves money and it can give one user the answer meant for another. With documents that not everybody may read, do not use it, or separate it by permission.

**From meter to money.** First **showback**: teams see what they use. Later **chargeback**: finance books it. Tag every resource with an owner. Remember the fixed costs; in a small system the gateway, search and logs often cost more than the tokens. Azure budgets warn, and data arrives 8 to 24 hours late, so they never stop anything ([budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets), page dated 2026-11-18). Foundry has **cost controls** in preview that can block calls ([cost controls](https://learn.microsoft.com/azure/foundry/concepts/cost-controls), page dated 2026-12-18).

**Not deployed by this kit:** several model deployments behind one gateway (challenge C12.1), the semantic cache with **Azure Managed Redis**, private access to the gateway, provisioned throughput, and **model router**, a Foundry model that picks another model for each question for a fee of 0.14 USD per 1 million input tokens.

## Interview questions

1. Twenty teams want to use the same models. What do you build first?
2. The model bill doubled last month. How do you find out why?
3. When is provisioned throughput the right choice?
4. A team says the gateway makes everything slower. What do you do?

<details>
<summary>Model answers</summary>

1. One Foundry resource with approved models, and a gateway in front with an identity for each team, a token limit per team and a log of tokens per team. Teams get access through a short request form, not through a key in an email. I start with showback, so everybody sees their use before anybody pays. The gateway is built from code, and it has an owner.
2. I split tokens by team, app and model, and I separate input from output. Then I compare the number of calls with the tokens per call. More calls point to growth, a loop or retries. More tokens per call point to a longer prompt or more chunks. A new model has another price. The traces of a few expensive questions usually show the cause.
3. When the traffic is large and steady, and slow answers cost more than the capacity. It is rarely the cheaper way. For gpt-5.4-mini, 15 units that are busy all month do work worth about 3,900 USD at token prices, and they cost about 10,950 USD by the hour. A one-month reservation costs about 3,900 USD, so it only breaks even at full use. I use it for predictable speed, send peaks to a normal pay-per-token deployment (**spillover**), and reserve only after some weeks of measuring.
4. I measure before I defend it. A trace shows the time inside the gateway and the time in the model. Normally the gateway takes milliseconds and the model seconds. If the time comes from waiting after a 429, the limit is too low or the traffic comes in bursts. If a policy calls another service, such as a safety check, I ask whether it must run before the answer.

</details>

## Exam skills

AZ-305 (design for cost, API integration), AI-103 (manage quota and cost), FinOps Practitioner for the vocabulary.
