# ADR 0011: Structured answers in the .NET API

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Module 02 needs a machine-readable answer contract in the `.NET` implementation while preserving the existing text API as the default. Models can fail to return valid JSON, so callers need a parser that never throws and must be able to count whether structured parsing succeeded.

The Python implementation is not part of this change and has not been ported. This ADR and its implementation scope apply only to `Fernhollow.Core.RagService` and the `.NET` API.

## Decision

- In the `.NET` implementation, `ANSWER_FORMAT=json` enables strict JSON-schema response format and structured parsing in `Fernhollow.Core.RagService`; `ChatOptions.AdditionalProperties` includes `strict: true`.
- The default `ANSWER_FORMAT=text` keeps the existing `.NET` answer and citation response shape unchanged.
- The schema requires `status`, `answer`, `steps`, `safety_warnings`, and `citations`, with no additional properties.
- Parsing is never-raising. Valid JSON is filtered to source numbers in range; plain text, broken JSON, and invalid Unicode surrogate sequences fall back to the text, citation markers, and `parsed=false`.
- JSON mode adds `status`, `steps`, `safety_warnings`, and `parsed` to `/api/chat`. Citations remain the existing numbered citation objects.

## Consequences

- Python consumers and text consumers keep working without configuration changes. The Python implementation is not ported and remains outside this scope.
- JSON clients can distinguish valid structured replies from fallback text using `parsed`.
- Invalid or unavailable structure does not turn a model reply into an API exception; it becomes a safe text fallback.
- The chat page displays steps as a list and safety warnings in a highlighted box when JSON fields are present.
