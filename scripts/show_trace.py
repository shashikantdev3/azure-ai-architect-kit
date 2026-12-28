"""Show what happens inside one question: every step and its time. No Azure needed.

  python scripts/show_trace.py "What is the wind speed limit for climbing the tower?"
  python scripts/show_trace.py --sources "What is the wind speed limit for climbing the tower?"
  python scripts/show_trace.py --puzzle 1 "What is the wind speed limit for climbing the tower?"

With --sources you also see which manuals the search found.
With --puzzle 1, 2 or 3 something is wrong with the app. Find out what, from the trace only.
See modules/10-observability.
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import replace

from _modes import MODES, PACKAGES_MISSING, apply_mode, load_documents


def break_something(rag, puzzle: int) -> None:
    """Spoiler: read the trace first."""
    if puzzle == 1:
        search = rag.retriever.search
        rag.retriever.search = lambda *a, **k: (time.sleep(1.5), search(*a, **k))[1]
    elif puzzle == 2:
        rag.min_score = 0.99
    elif puzzle == 3:
        retrieve = rag.retrieve
        rag.retrieve = lambda question: [retrieve(question) for _ in range(6)][-1]


def source_lines(hits: list, min_score: float | None) -> list[str]:
    """The pieces that the model gets, best first."""
    if not hits:
        reason = "" if min_score is None else f" No piece had {min_score} points or more."
        return [f"Manuals found: none.{reason}"]
    return ["Manuals found:"] + [
        f"  [{number}] {hit.score:.2f}  {hit.chunk.doc_id}: {hit.chunk.section}"
        for number, hit in enumerate(hits, start=1)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("question")
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--puzzle", type=int, choices=(1, 2, 3))
    parser.add_argument("--sources", action="store_true", help="also show the manuals found")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        import opentelemetry.sdk  # noqa: F401
    except ImportError:
        print(PACKAGES_MISSING)
        return 1

    apply_mode(args.profile)

    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.telemetry import record, trace_service

    settings = Settings.from_env()
    settings = replace(settings, search_provider="memory") if args.puzzle else settings
    rag = build_service(settings)
    load_documents(settings, rag)
    if args.puzzle == 1:
        break_something(rag, 1)
    rag = trace_service(rag)
    if args.puzzle in (2, 3):
        break_something(rag, args.puzzle)

    with record("answer one question") as traces:
        answer = rag.answer(args.question)
    print("\n".join(traces[0].lines()))
    if args.sources:
        print("\n".join(["", *source_lines(answer.hits, settings.min_score)]))
    print(f"\n{answer.text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
