"""Tasks 02.2, 02.4 and 02.5: ask for an answer in fixed fields, and read what comes back.

  python modules/02-prompts-and-structured-outputs/starter/try_structured.py --samples
  python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode stub
  python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode local
  python modules/02-prompts-and-structured-outputs/starter/try_structured.py --mode payg

The stub model ignores response_format, so you will see the fallback path (parsed: false).
A local model may or may not follow the schema. On Azure, strict mode should follow it.
Uses your functions from structured_starter.py. For one that you
have not written yet, it uses the reference answer and says so.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from _starter import load_starter

impl = load_starter(HERE, "structured_starter")

FORMAT_RULES = """

Output format: reply with JSON only, matching the schema you were given.
- status: "not_in_sources" when the sources do not answer the question, otherwise "answered".
- citations: the source numbers you used.
- safety_warnings: safety rules from the sources that apply to this question."""

# What models really send back, sooner or later. Written by hand; every reply has 3 sources.
SAMPLES = {
    "a perfect reply": (
        '{"status": "answered", "answer": "Lock the rotor first.", "steps": [],'
        ' "safety_warnings": [], "citations": [1]}'
    ),
    "wrapped in a code block": (
        '```json\n{"status": "answered", "answer": "Lock the rotor first.", "steps": [],'
        ' "safety_warnings": [], "citations": [2]}\n```'
    ),
    "names source 9 of 3": (
        '{"status": "answered", "answer": "Lock the rotor first.", "steps": [],'
        ' "safety_warnings": [], "citations": [1, 9]}'
    ),
    "plain text": "Lock the rotor first [1].",
    "cut off in the middle": '{"status": "answered", "answer": "Lock the ro',
    "empty": "",
}


def show_samples() -> int:
    print(f"{'the model sends':26} {'parsed':7} {'status':15} {'sources':8} answer")
    for name, reply in SAMPLES.items():
        out = impl.parse_answer(reply, 3)
        sources = ", ".join(str(n) for n in out["citations"]) or "-"
        print(f"{name:26} {out['parsed']!s:7} {out['status']:15} {sources:8} {out['answer'][:45]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    from _modes import MODES, apply_mode

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", choices=MODES, default="stub")
    parser.add_argument(
        "--question", default="How do I lock out a turbine before working in the nacelle?"
    )
    parser.add_argument("--no-schema", action="store_true", help="Ask for JSON in words only")
    parser.add_argument("--samples", action="store_true", help="Six ready replies, no model")
    args = parser.parse_args(argv)
    if args.samples:
        return show_samples()

    apply_mode(args.mode)
    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.ingest import ingest
    from fernhollow.rag import SYSTEM_PROMPT, build_context

    settings = Settings.from_env()
    service = build_service(settings)
    if settings.search_provider == "memory":
        ingest(settings.data_dir, service.embedder, service.retriever)
    hits = service.retrieve(args.question)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + FORMAT_RULES},
        {
            "role": "user",
            "content": f"Sources:\n{build_context(hits)}\n\nQuestion: {args.question}",
        },
    ]
    fmt = None if args.no_schema else impl.response_format(impl.answer_schema())
    result = service.chat.complete(messages, response_format=fmt)
    print("Raw reply:\n" + result.text + "\n")
    print("Parsed:\n" + json.dumps(impl.parse_answer(result.text, len(hits)), indent=2))
    print("\nTokens:", result.usage or "not reported")
    return 0


if __name__ == "__main__":
    sys.exit(main())
