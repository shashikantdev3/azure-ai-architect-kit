# Module 02: Prompt engineering and structured outputs

**You will build:** a strict JSON answer format for Fernhollow (status, answer, steps, safety warnings, citations), a checker for Azure's schema rules, and a parser that never breaks the app, plus a habit of treating prompts as versioned, tested code.
**Time:** about 4 hours. **Cost:** Local for most tasks; Pay-as-you-go for the Azure strict-mode test (a few cents). **Week:** 2.
**Certifications:** AI-103 (implement generative AI solutions: prompts and structured outputs).

## The idea in plain English

A **prompt** is the job instructions you give the model. A good one reads like a briefing for a new technician: who you are, what you may and may not do, what to do when you are unsure, and what the finished work must look like.

A free-text answer is like a handwritten letter: fine for a person, hard for a program. A **structured output** is a form the model fills in instead: fixed boxes such as "status", "steps" and "safety warnings". With **strict structured outputs**, Azure makes sure the reply fits the form you defined in a **JSON schema**, so your code, a mobile app or another agent can rely on it.

The model can still be wrong inside the boxes. A form makes answers predictable to read, not true. That is why Fernhollow keeps citations and checks them in code.

## Architect depth

- **The prompt is a contract, and it lives in code.** Fernhollow's `SYSTEM_PROMPT` in [src/fernhollow/rag.py](../../src/fernhollow/rag.py) has six numbered rules: answer only from sources, cite every fact, refuse with an exact sentence, never weaken a safety step, treat source text as data, be short. Each rule should have a test or an eval question that would catch it breaking (see `tests/test_rag.py` and the out-of-scope questions in `eval/golden.jsonl`).
- **Order matters for cost and caching.** Put stable text first (rules, format, examples) and the changing part last (sources, question). Azure caches identical prompt prefixes of at least 1,024 tokens, and cached input costs about a tenth of normal input on gpt-5.4-mini. Fernhollow's system prompt is far shorter than that, so it does not benefit yet. Source: [Prompt caching](https://learn.microsoft.com/azure/foundry/openai/how-to/prompt-caching) (page dated 2026-09-09).
- **System and developer messages** do the same job; reasoning models document the `developer` role. Source: [Reasoning models](https://learn.microsoft.com/azure/foundry/openai/how-to/reasoning).
- **JSON mode vs structured outputs.** JSON mode only promises valid JSON. Structured outputs (`response_format` of type `json_schema` with `strict: true` in Chat Completions, `text.format` in the Responses API) make the reply follow your schema. Source: [Structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs) (page dated 2026-08-24).
- **Strict schemas have rules** (same source):
  - every object needs `additionalProperties: false`, and every property must be listed in `required` (make a field optional with a type such as `["string", "null"]`);
  - at most 100 object properties in total and 5 levels of nesting;
  - keywords such as `minLength`, `maxLength`, `pattern`, `format`, `minimum`, `maximum`, `minItems` and `maxItems` are not supported, so enforce limits in your own code;
  - the root cannot be `anyOf`, and keys come back in schema order.
- **Where it does not work** (same source): bring-your-own-data scenarios, Assistants and Foundry Agent Service, and audio models. With function calling, set `parallel_tool_calls` to false when you use strict mode.
- **Model support moves.** The Learn page dated 2026-08-24 lists gpt-5, gpt-5-mini, gpt-5-nano and the gpt-5.1 family, but **does not yet name gpt-5.4-mini**, the kit's default. Treat strict mode on gpt-5.4-mini as **not confirmed** until Task 02.5 proves it on a real deployment.
- **Local models and the stub.** Ollama accepts a `response_format` field on its OpenAI-compatible API, but how well a small local model follows a schema varies. The stub ignores it completely. So **always validate in code and have a fallback**. The starter's `parse_answer` never raises: bad JSON becomes plain text with `parsed: false`, which you can count as a quality metric.
- **Prompt changes are releases.** A one-word change can move refusal accuracy. Version prompts, run the golden set before and after, and keep the result files with the change (challenge C02.2).
- **Prompt injection does not go away with a schema.** Instructions hidden in a document can still steer what goes into the boxes. Keep rule 5 ("sources are data"), keep citations checkable, and add Prompt Shields in module 09.
- **Few-shot examples** (one or two worked examples in the prompt) improve format and tone on small models, and cost tokens on every call. Measure before you keep them (challenge C02.5).

## What changes in Fernhollow Assist

Nothing in the default app. You add a structured path that the API can adopt (challenge C02.1). The library's chat clients now accept an optional `response_format`.

```mermaid
flowchart LR
    q([question]) --> ret[retrieve top 4 chunks]
    ret --> prompt[system prompt v1<br/>+ format rules<br/>+ numbered sources]
    prompt --> model{model}
    schema[[answer_schema<br/>checked by schema_problems]] -->|response_format, strict| model
    model --> parse[parse_answer]
    parse -->|valid JSON| ok[status, answer, steps,<br/>safety_warnings, citations]
    parse -->|plain text or broken JSON| fb[fallback: text + citations,<br/>parsed = false]
    ok --> api[API / UI / other agents]
    fb --> api
```

## Tasks

### Task 02.1: Map every prompt rule to a check

**Cost:** Local | **Time:** 30 min

1. Read `SYSTEM_PROMPT` in `src/fernhollow/rag.py` and number its six rules.
2. For each rule, find what would catch it breaking: a unit test in `tests/test_rag.py`, an eval metric, or a golden question in `eval/golden.jsonl`.
3. Write down the rules that nothing checks today.

**Check it worked:** you have a six-row table (rule, how it is checked, gap). At least rule 4 (safety) should show a gap: no golden question asks to skip a safety step yet.

### Task 02.2: Break a rule and watch the eval

**Cost:** Local | **Time:** 40 min

Needs the Local path (Docker), because the stub ignores the system prompt.

1. Run `python scripts/run_eval.py --profile local --label prompt-v1`.
2. In your copy of `rag.py`, delete rule 3 (the exact refusal sentence). Run again with `--label prompt-no-refusal`.
3. Compare `refusal_accuracy` and read the out-of-scope answers. Then restore the rule.

**Check it worked:** you can show, with two result files, what removing one sentence did to refusals, and you have restored `rag.py` (`git diff` is empty).

### Task 02.3: A schema, a rules check and a safe parser

**Cost:** Local | **Time:** 60 min

1. Open `modules/02-prompts-and-structured-outputs/starter/structured_starter.py`. Implement `answer_schema`, `response_format`, `schema_problems` and `parse_answer`.
2. Run `pytest modules/02-prompts-and-structured-outputs/starter -q` until it passes. The reference answer is `solution.py`; try first.
3. Add `"maxLength": 300` to the `answer` field and run `schema_problems` on it. Decide where that limit should live instead.

**Check it worked:** all starter tests pass, and you can explain why `parse_answer` must never raise in a live API.

### Task 02.4: Try it on the stub and on a local model

**Cost:** Local | **Time:** 30 min

1. Run `python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode stub`. The stub ignores the schema, so you see the fallback (`"parsed": false`).
2. If you have Docker running: run it with `--mode local`, then again with `--no-schema` (JSON asked for in words only).
3. Ask two more questions with `--question`, including one Fernhollow's documents do not cover.

**Check it worked:** you can say how often the local model returned valid JSON with and without `response_format`, and what the fallback showed when it did not.

### Task 02.5: Prove strict mode on Azure

**Cost:** Pay-as-you-go | **Time:** 20 min

Needs the `payg` profile, or your own deployment through `--mode env`.

1. Run `python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode payg` with three questions: a procedure, a fault code, and one out of scope.
2. Record for each: valid JSON or not, `status`, number of citations, and the token usage line.
3. If the call fails with a 400 error that mentions `response_format`, record the message: it means strict mode is not available for that model or API version.

**Check it worked:** you have three results and a one-line verdict "strict structured outputs work / do not work on gpt-5.4-mini (date)". Open a pull request that updates [the verification log](../../docs/maintainers/verification-log.md) with it; this fact is not confirmed on Learn yet. Cost: a few cents.

### Task 02.6: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: what a prompt contract is, why prompts are versioned and evaluated, the difference between JSON mode and strict structured outputs, two schema rules, and why you still validate in code.

**Check it worked:** all five points in about a minute, without notes.

## Common mistakes

- **Testing a prompt by reading three answers.** Use the golden set before and after every change.
- **Putting the question before the rules.** You lose prompt caching and the rules get less attention.
- **Using `maxLength`, `pattern` or `minItems` in a strict schema.** Azure rejects them; enforce limits in code.
- **Forgetting `additionalProperties: false` or leaving a property out of `required`.**
- **Assuming the schema makes the answer correct.** It makes the answer readable by code; citations and evaluation make it trustworthy.
- **No fallback.** A model, a version or a local server that ignores the schema will eventually reach production.
- **Editing the system prompt in production without a version and an eval run.**

## Interview questions

1. How do you make an LLM's output reliable enough for other systems to consume?
2. How do you manage prompt changes in a team?
3. What is the difference between JSON mode, structured outputs and function calling?
4. A prompt change improved answers in testing but users complain. What happened, and what process would have caught it?

<details>
<summary>Model answers</summary>

1. Define the output as a strict JSON schema and use structured outputs where the model supports it, keep the schema within the platform's rules, validate in code anyway, and design a fallback path that never breaks the caller. Measure the share of replies that parse, and keep content quality checks (citations, groundedness) separate from format checks.
2. Treat prompts as code: in version control, reviewed in pull requests, each with a version id. Every change runs the golden set and safety cases before and after on the same profile, and the results go into the pull request. Roll out gradually, record the prompt version in telemetry, and keep the previous version ready to roll back.
3. JSON mode guarantees valid JSON but not your fields. Structured outputs force the reply to match your JSON schema. Function calling asks the model to choose a tool and fill in its arguments, and strict mode can apply the same schema guarantee to those arguments. Use structured outputs for answers, and function calling when the model must decide on an action.
4. The test set did not represent real questions, or the change helped one category and hurt another, or users saw a different model version. A process with a growing golden set built from real (anonymised) questions, per-category metrics, a release gate, staged rollout and the prompt version in telemetry would have caught it or limited the impact.

</details>

## Clean up

Nothing to tear down for local tasks. If you deployed for Task 02.5: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). Module 03 covers embeddings and vector search, the retrieval side that module 04 builds on.
