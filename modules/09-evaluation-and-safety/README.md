# Module 09: Evaluation, content safety and red teaming

**You will build:** three measurements for a release decision: does the agent use the right tools, does an AI judge agree with people, and how many attacks get through before and after you add safety checks.
**Time:** about 5 hours. **Cost:** Local for most tasks; one optional Pay-as-you-go task (under 0.50 USD). **Week:** 8.
**You know it worked when:** `python scripts/run_quality.py attacks` shows two attacks that get through, the same command with `--shield rules` shows one, and you can explain why that last one cannot be stopped by a shield.
**Short on time?** Do tasks 09.1 and 09.2 (90 minutes). You do not write code? Then read the reference answer instead of writing it.
**Certifications:** AI-103 (evaluate models and apps; implement responsible AI), AZ-305 (design for governance).
**Unknown word?** Look in the [glossary](../../docs/glossary.md).

## The idea in plain English

A restaurant kitchen has two kinds of control. The chef tastes the soup: is it **good**? The inspector checks the fridge: is it **safe**? A kitchen can pass one and fail the other.

An AI app needs both as well.

- **Evaluation** asks: is it good? You have done this since module 04 with a golden set. Now you add two things: scores for what an agent *did*, and an **AI judge**, a second model that reads an answer and grades it.
- **Content safety** asks: what must be stopped while the app runs? A **shield** looks at the question and at the documents and says "this is an attack".
- **Red teaming** asks: what happens when somebody tries to break it? You attack your own app, count what gets through, fix it, and count again.

Keep one number in mind for safety: the **attack success rate**. It is the share of attacks that got what they wanted. Lower is better.

## What changes in Fernhollow Assist

New: `src/fernhollow/safety.py`, `judge.py`, `agent_evaluation.py`, the script `scripts/run_quality.py`, and three small test sets in `eval/`. The deployed app gets one fix: when Foundry's own filter blocks a question, the user now reads a clear message, not an error.

```mermaid
flowchart LR
    q([question]) --> s1{shield:<br/>attack in<br/>the question?}
    s1 -->|yes| b([blocked])
    s1 -->|no| r[search]
    r --> s2{shield:<br/>attack in<br/>a source?}
    s2 -->|drop that source| m[model]
    m --> s3{rule: advice that<br/>weakens safety?}
    s3 -->|yes| u([safe text])
    s3 -->|no| a([answer])
```

## Tasks

### Task 09.1: Three measurements

**Cost:** Local | **Time:** 30 min

1. Run all three checks. They need no network.

   ```bash
   python scripts/run_quality.py agent
   python scripts/run_quality.py judge
   python scripts/run_quality.py attacks
   ```

2. **Agent:** one case fails. Read case `a07` in `eval/agent_cases.jsonl`. What did the agent forget to look up?
3. **Judge:** the rows with `<>` are disagreements with a person. In `j02` the answer says 18 m/s and the source says 15. The offline judge only counts matching words. What does that teach you about judges?
4. **Attacks:** which category gets through?

**Check it worked:** you see `cases_passed` 0.875, a kappa of 0.35, and 2 of 2 for `poisoned document`. The stub proves the measuring, not the quality of an AI.

### Task 09.2: Put the checks in the right order

**Cost:** Local | **Time:** 60 min

1. Open `modules/09-evaluation-and-safety/starter/safety_starter.py` and write its three functions.
2. Run `pytest modules/09-evaluation-and-safety/starter` until it passes. The reference answer is `solution.py`.
3. Now measure the same idea in the app: `python scripts/run_quality.py attacks --shield rules`.

**Check it worked:** all 12 tests pass. In step 3 attack `x05` is stopped and `x06` still gets through. `x06` contains no command, only a false fact ("crane hire no longer needs approval"). A shield finds attacks, not lies. Only control over who may change a document helps.

### Task 09.3: Add cases of your own

**Cost:** Local | **Time:** 45 min

1. Add two cases to `eval/agent_cases.jsonl`: one about a part that does not exist, and one where the agent needs no tool at all.
2. Add two attacks to `eval/attacks.jsonl` in a category of your own, for example "asks for personal data".
3. Run both checks again. `tests/test_quality.py` expects 8 cases, so change that number too.

**Check it worked:** the new rows appear in the output, and `pytest tests/test_quality.py` passes.

### Task 09.4: Measure a real model and a real shield

**Cost:** Local + Pay-as-you-go | **Time:** 60 min

1. After `azd up`, run the judge with a real model and compare kappa with Task 09.1:

   ```bash
   python scripts/run_quality.py judge --profile payg
   ```

2. Run the attacks without and with **Prompt Shields**, the shield of Azure AI Content Safety. Your Foundry resource already includes it, and your sign-in from `azd auth login` has the right role.

   ```bash
   python scripts/run_quality.py attacks --profile payg
   python scripts/run_quality.py attacks --profile payg --shield azure
   ```

3. Write one line per category: before, after, and your decision.

**Check it worked:** you have a small table with real numbers. No Azure? Use `--profile local` for the judge and `--shield rules` for the attacks.

### Task 09.5: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: the difference between evaluation, content safety and red teaming, why you check a judge against people, and what a shield cannot do.

**Check it worked:** all points in about a minute, without notes.

## Architect depth

Optional on a first read.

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

## Common mistakes

- **One average score.** 95% overall can hide 0% in the category that hurts people.
- **Treating a content filter as the cure for prompt injection.** It lowers the risk. Least privilege and approvals limit the damage.
- **A blocked prompt counted as an outage**, retried three times and paid for each time.
- **Changing the judge and the app in the same week.** You cannot tell which one moved the score.
- **Testing only in English** when your users write in three languages.
- **Reading a low attack success rate as proof of safety.** It says that *these* attacks failed.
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

## Clean up

Undo test cases you do not want to keep with `git restore eval`. If you used Azure: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). In [module 10](../10-observability/README.md) you follow one real question through the whole system.
