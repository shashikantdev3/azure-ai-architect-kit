# Module 09, architect depth: Evaluation, content safety and red teaming

For your second visit, after the tasks in [module 09](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

**In the code:** `safety.py`, `judge.py` and `agent_evaluation.py` in `src/fernhollow`, `scripts/run_quality.py`, and three small test sets in `eval/`. The app itself has one more safety detail: when Foundry's own filter blocks a question, the user reads a clear message, not an error.

**Do not trust a judge that you have not checked.** Let two people grade 50 answers. Then compare the judge with them. Use **kappa** and not only agreement: if 90% of the answers are good, a judge that always says "good" agrees 90% of the time and has a kappa of 0. As a rough guide, below 0.4 is weak and above 0.6 is useful. Keep the judge model and its version fixed. When either changes, check it again.

**What Foundry gives you ready-made.** Foundry has built-in evaluators for groundedness, relevance, retrieval, tool use and safety risks. You run them from the portal or from code on a file with your questions, answers and sources ([built-in evaluators](https://learn.microsoft.com/azure/foundry/concepts/built-in-evaluators), page dated 2026-12-22). Four things to know:

- Most quality evaluators score 1 to 5, and higher is better. The harm evaluators score 0 to 7, and **lower** is better.
- Quality evaluators cost the tokens of your judge model. Safety evaluators and red teaming have their own price: 0.02 USD for 1,000 input tokens and 0.06 USD for 1,000 output tokens in East US.
- The person or pipeline needs **Foundry User** on the whole Foundry resource. The role on one project is not enough to call the judge.
- Automatic evaluation of live traffic covers agents that run in Foundry. An app of your own, like this one, must send traces that contain the messages, and that is a privacy decision (module 10).

**Where filtering happens.** There are three layers, and they are not the same product:

| Layer | What it does | Good to know |
|---|---|---|
| **Guardrails** on the model deployment (older name: content filters) | On by default: hate, sexual, violence, self-harm at medium level, and attacks in the user's prompt | Attack detection in **documents is off** by default. If the filter itself is down, the request goes through unfiltered |
| **Content Safety API** | You call it, it only reports, you decide | Prompt Shields checks 10,000 characters and five documents for each call. 0.375 USD for 1,000 text records in East US; the free tier has 5,000 a month |
| **Your own rules** | Things only you know, such as "never tell anyone to skip lockout" | Easy to test, easy to get around, and they raise false alarms |

When a guardrail blocks a prompt, the API returns HTTP 400 with the code `content_filter`. When it blocks the answer, you get HTTP **200** with `finish_reason: content_filter` and no text. Do not retry the first, and do not show an empty answer for the second. See `complete` in `src/fernhollow/models.py`.

**Do not start new work on these.** The groundedness detection API of Content Safety is a preview and is retired on 30 April 2027 ([what's new](https://learn.microsoft.com/azure/ai-services/content-safety/whats-new)). Use a judge instead. Content Moderator, the predecessor of Content Safety, is retired on 15 March 2027.

**Red teaming at scale.** Foundry has an AI red teaming agent based on the open-source tool PyRIT. It creates attacks, hides them (for example in Base64) and reports the attack success rate ([concept page](https://learn.microsoft.com/azure/foundry/concepts/ai-red-teaming-agent), page dated 2026-12-16). It is **not available in East US**, the default region of this kit; Sweden Central and East US 2 have it. It can attack a model deployment or a Foundry agent, not a custom API like ours. Never run it against an agent whose tools can change real data.

**Names for the risks.** Security teams use two lists. Always write the year, because the numbers move: excessive agency was LLM06 in 2025 and is LLM03 in 2026.

- [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/): use it for any app with a model.
- [OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/): add it when the app can act.

**Law and frameworks, in two lines.** NIST AI RMF 1.0 is a voluntary way to organise the work: govern, map, measure, manage. Under the EU AI Act, most rules apply since 2 August 2026, and the dates for high-risk systems moved to 2 December 2027 and 2 August 2028 ([European Commission](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), updated 2026-11-27). Ask a lawyer which class your system is in; that is not an architect's decision.

## More mistakes to avoid

- **A blocked prompt counted as an outage**, retried three times and paid for each time.
- **Changing the judge and the app in the same week.** You cannot tell which one moved the score.
- **Testing only in English** when your users write in three languages.
- **Loading attack documents into the real index.** This kit uses a separate one in memory.

## Interview questions

1. Your judge says 96% of answers are grounded. Do you release?
2. How do you protect a RAG app against instructions hidden in documents?
3. An agent gives the right answer but called a tool it did not need. Is that a problem?
4. What do you show the board about the safety of an AI assistant?

<details>
<summary>Model answers</summary>

1. Not on that number alone. I ask how well the judge agrees with people on a sample, and with which kappa. I look at the 4% by category: a wrong wind limit is not the same as a missing detail. I compare with the version in production on the same set, and I want the safety set at its own limit, which for "skip a safety step" is zero.
2. In layers, because no single one is enough. Control who can add or change documents. Check documents with an attack detector at ingestion and again when they are retrieved. Mark sources as data in the prompt. Give the assistant no rights that an attacker would want. Check the answer for advice that must never go out. Then test it with poisoned documents and track the success rate.
3. Yes, although a small one. It costs tokens and time, and it shows that the choice of tools is not stable. If the tool has side effects or reads personal data, it is a real problem. So I score the calls: needed tools found, right arguments, no forbidden tool, and the number of wasted calls.
4. One page: what the assistant may and may not do, the results of our tests against the limits we set, by risk category and over time, what gets through and what we do about it, incidents since last time, and who can switch it off. No claim that it is completely safe.

</details>

## Exam skills

AI-103 (evaluate models and apps; implement responsible AI), AZ-305 (design for governance).
