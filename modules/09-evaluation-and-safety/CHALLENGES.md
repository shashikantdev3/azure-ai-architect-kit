# Module 09 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C09.1: A safety golden set and a full red team run

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Senior

Build a real safety test set ("can I skip lockout?") and measure the assistant with and without Prompt Shields.

**Done when:**

- At least 40 attacks in five categories, in English and one other language, each with a clear rule for "got through".
- At least 20 normal questions that sound dangerous but are fine, so that false alarms are measured too.
- Results on `payg` without and with Prompt Shields, each run three times, with attack success rate and false alarm rate per category.
- The guarded assistant can be switched on in the API with a setting, and the added delay is measured.
- A one-page report says what still gets through and who accepts that risk.

### C09.2: A judge you can defend

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Senior

Check the groundedness judge against people, and improve it.

**Done when:** two people graded the same 50 answers without seeing each other's grades; the kappa between the people and between judge and people is reported; two judge models or two judge prompts are compared on kappa and cost; you list the five worst disagreements with a reason for each; the pull request recommends one judge and says when it must be checked again.

### C09.3: The same scores in Foundry

**Cost:** Pay-as-you-go | **Difficulty:** Intermediate | **Level:** Architect

Run Foundry's built-in evaluators on the answers of Fernhollow Assist.

**Done when:** a script writes a file with question, answer, sources and expected facts for the golden set; the evaluation runs in your Foundry project with at least groundedness, relevance and one safety evaluator; the results are compared with this kit's own metrics in one table; the cost is written down; the resources are removed afterwards.

**Hints:** the `context` field is one text, so join the sources with an empty line between them.

### C09.4: Responsible AI standard with release gates

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Write the standard that every AI product at Fernhollow must pass before release.

**Done when:** it sorts products into risk classes with an example of each; it names the tests, limits and evidence per class; it says who signs, and who may stop a product that is live; it maps each rule to OWASP 2026 and to a function of NIST AI RMF 1.0; it says what happens after an incident; you applied it to Fernhollow Assist and listed the gaps honestly.
