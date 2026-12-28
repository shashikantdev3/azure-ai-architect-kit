"""Keep the index equal to the documents: new, changed and deleted ones.

  python scripts/sync_documents.py --demo                # a story in four steps, no network
  python scripts/sync_documents.py --profile payg        # your real index
  python scripts/sync_documents.py --profile payg --dry-run

For a real index the ledger is a file in .sync/. See modules/14-data-for-ai.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from _modes import MODES, ROOT, apply_mode

QUESTION = "Who approves crane hire?"


def show(title: str, plan, embedded: int, total: int) -> None:
    print(f"\n{title}")
    counts = f"new {len(plan.new)}, changed {len(plan.changed)}, deleted {len(plan.deleted)}"
    print(f"  {counts}, unchanged {plan.unchanged}")
    print(f"  embedded {embedded} chunks; the index holds {total}")


def demo(rag, recipe: str, sizes: dict[str, int]) -> int:
    from fernhollow.incremental import Ledger, sync

    with tempfile.TemporaryDirectory() as folder:
        docs = Path(folder) / "docs"
        shutil.copytree(ROOT / "data" / "docs", docs)
        note = docs / "crane-note.md"
        note.write_text(
            "# Crane hire note\n\n## Crane hire approval\n\nThe site manager approves crane hire."
            "\n\n## Crane hire phone list\n\nCrane hire desk: extension 210.\n",
            encoding="utf-8",
        )
        ledger = Ledger(Path(folder) / "ledger.json", recipe)

        def step(title: str) -> None:
            plan, embedded = sync(docs, rag.embedder, rag.retriever, ledger, **sizes)
            show(title, plan, embedded, rag.retriever.count())
            sources = [c.source for c in rag.answer(QUESTION).citations]
            print(f"  '{QUESTION}' uses: {', '.join(sources) or 'no source'}")

        step("1. First run: everything is new")
        step("2. Nothing changed")
        note.write_text(
            "# Crane hire note\n\n## Crane hire approval\n\nThe safety lead approves crane hire.\n",
            encoding="utf-8",
        )
        step("3. One document became shorter")
        note.unlink()
        step("4. That document was deleted")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="show the plan, change nothing")
    parser.add_argument("--allow-mass-delete", action="store_true")
    args = parser.parse_args()

    apply_mode(args.profile)

    from fernhollow.chunking import load_folder
    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.incremental import Ledger, forget_if_empty, make_plan, sync
    from fernhollow.release import describe, fingerprint

    settings = Settings.from_env()
    if not args.demo and settings.search_provider == "memory":
        parser.error("the stub index lives in memory only; use --demo or another --profile")
    recipe = describe(settings)["index"]
    sizes = {
        "chunk_max_chars": settings.chunk_max_chars,
        "chunk_overlap": settings.chunk_overlap,
    }
    rag = build_service(settings)
    if args.demo:
        return demo(rag, recipe, sizes)
    # One ledger per index. The address is part of the name: two environments, two ledgers.
    address = fingerprint(settings.search_endpoint, settings.qdrant_url, settings.search_index)
    path = ROOT / ".sync" / f"{settings.search_provider}-{address}.json"
    ledger = Ledger(path, recipe)
    if args.dry_run:
        forget_if_empty(ledger, rag.retriever)
        plan = make_plan(load_folder(settings.data_dir), ledger)
        show("Plan only, nothing was changed", plan, 0, rag.retriever.count())
        return 0
    held = rag.retriever.count()
    if held and not ledger.documents:
        print(f"NOTE: the index already holds {held} chunks, and there is no ledger for it.")
        print(
            "      Documents that were withdrawn earlier stay in it. To be sure, delete the index."
        )
    plan, embedded = sync(
        settings.data_dir, rag.embedder, rag.retriever, ledger, args.allow_mass_delete, **sizes
    )
    show("Done", plan, embedded, rag.retriever.count())
    return 0


if __name__ == "__main__":
    sys.exit(main())
