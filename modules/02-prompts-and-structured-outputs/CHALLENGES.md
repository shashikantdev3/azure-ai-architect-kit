# Module 02 challenges

Build one in your fork and send it back as a pull request. Claim it first with the **Claim a challenge** issue template. Workflow: [CONTRIBUTING.md](../../CONTRIBUTING.md). Levels are explained in [docs/role-levels.md](../../docs/role-levels.md).

## Challenges

### C02.1: Structured answers in the API

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Architect

Add a setting `ANSWER_FORMAT=json`. When it is on, `RagService` asks for the module 02 schema, parses the reply with a never-raising parser, and `/api/chat` returns `status`, `answer`, `steps`, `safety_warnings` and `citations`. The chat page shows steps as a list and safety warnings in a highlighted box.

**Done when:** the default (`text`) behaves exactly as today; unit tests with a fake model cover valid JSON, plain text and broken JSON; the API response includes `parsed` so it can be counted; the stub eval gate still passes; an ADR records the decision and the fallback.

**Hints:** move the schema and parser from `modules/02-prompts-and-structured-outputs/starter/solution.py` into `src/fernhollow/`, with tests in `tests/`.

### C02.2: Prompt versions and a regression gate

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Move the system prompt to versioned files (for example `src/fernhollow/prompts/answer-v1.md`), select the version with a setting, and record the prompt version in eval results and telemetry. Add `scripts/compare_eval.py`, which compares two result files and fails when a metric drops by more than a set margin.

**Done when:** the eval result JSON includes `prompt_version`; `compare_eval.py` has unit tests and a clear table output; the PR shows a before and after comparison on the Local profile for a real prompt change; CONTRIBUTING or REVIEWING explains the rule "a prompt change needs a comparison".

### C02.3: Prompt and output contract standard

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Principal

Write the standard every team must follow when it ships a prompt: `docs/standards/prompt-contract.md`. It covers required sections (role, rules, refusal sentence, data-not-instructions rule, output format), schema rules, versioning, review and evaluation before release, safety test cases, and logging of prompt versions. Then make part of it checkable: `scripts/check_prompts.py` lints prompt files against the standard and runs in CI.

**Done when:** the standard is short enough to read in ten minutes and says what is mandatory versus recommended; the lint has unit tests and passes on Fernhollow's prompt; the threat model has a delta for prompt injection controls the standard requires; an ADR explains what is centralised and what teams decide themselves.

### C02.4: Safety warnings that are never dropped

**Cost:** Pay-as-you-go | **Difficulty:** Advanced | **Level:** Architect

When a question touches a procedure with safety rules (lockout/tagout, climbing limits, cold weather), the structured answer must carry the relevant `safety_warnings`. Add golden questions that expect a warning, a metric `safety_warning_rate`, and prompt or schema changes that raise it.

**Done when:** at least six new golden questions have an `expected_warning` keyword; the eval reports `safety_warning_rate`; you ran it on `payg` before and after your change and committed both result files; the rate is at least 0.9 with no drop in `hit_rate` or `refusal_accuracy`.

### C02.5: Few-shot or zero-shot, measured

**Cost:** Local | **Difficulty:** Intermediate | **Level:** Senior

Add one or two worked examples to the prompt (few-shot) behind a setting, and measure whether they are worth their tokens on a local model and, if you can, on Azure.

**Done when:** a report in `docs/experiments/few-shot.md` shows quality metrics, parse rate (share of replies that are valid JSON), average prompt tokens and cost per 1,000 questions for both variants, on the same profile and golden set; it ends with a recommendation per model size.
