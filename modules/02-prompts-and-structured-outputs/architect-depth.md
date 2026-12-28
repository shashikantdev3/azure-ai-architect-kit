# Module 02, architect depth: Prompt engineering and structured outputs

For your second visit, after the tasks in [module 02](README.md). You need this page when you design such a system for real users, or before an interview.

- **Keep the prompt in the code, with versions and reviews.** Fernhollow's `SYSTEM_PROMPT` in [src/fernhollow/rag.py](../../src/fernhollow/rag.py) has six numbered rules: answer only from sources, cite every fact, refuse with an exact sentence, never weaken a safety step, treat source text as data, be short. Each rule should have a test or an eval question that would catch it breaking (see `tests/test_rag.py` and the out-of-scope questions in `eval/golden.jsonl`).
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

## Exam skills

AI-103 (implement generative AI solutions: prompts and structured outputs).
