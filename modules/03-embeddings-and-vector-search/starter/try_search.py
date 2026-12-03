"""Tasks 03.1, 03.3 and 03.4: embeddings and three kinds of search, on your own machine.

  python modules/03-embeddings-and-vector-search/starter/try_search.py similar --mode stub
  python modules/03-embeddings-and-vector-search/starter/try_search.py search --question "Y-310"
  python modules/03-embeddings-and-vector-search/starter/try_search.py compare --mode local

Only the embedding model comes from the mode (stub hashing, a local model, or Azure in payg).
The index is built in memory by this script with your vector_search_starter.py functions,
or solution.py when STARTER_IMPL=solution. Nothing is written to Qdrant or Azure AI Search.
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts")]
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "vector_search_starter"
)

SENTENCES = [
    "Lock the rotor with the rotor lock pin before entering the nacelle.",
    "Insert the locking pin so the rotor cannot turn while you work inside.",
    "Change the gearbox oil every 30 months.",
    "Fault code Y-310 means the yaw motor drew too much current.",
    "The canteen opens at seven in the morning.",
]


def load_index(embedder):
    from fernhollow.chunking import chunk_document, load_folder
    from fernhollow.models import tokenize

    chunks = [c for doc in load_folder(ROOT / "data" / "docs") for c in chunk_document(doc)]
    vectors = []
    for start in range(0, len(chunks), 16):
        vectors.extend(embedder.embed([c.text for c in chunks[start : start + 16]]))
    by_id = {c.id: c for c in chunks}
    items = list(zip([c.id for c in chunks], vectors, strict=True))
    terms = {c.id: tokenize(f"{c.title} {c.section} {c.text}") for c in chunks}
    return by_id, items, terms


def three_rankings(question, embedder, items, terms, k):
    from fernhollow.models import tokenize

    query_vector = embedder.embed([question])[0]
    vector = impl.exact_top_k(query_vector, items, k)
    keyword = impl.rank(impl.bm25_scores(tokenize(question), terms))[:k]
    hybrid = [doc_id for doc_id, _ in impl.rrf([vector, keyword])[:k]]
    return {"vector": vector, "keyword": keyword, "hybrid": hybrid}


def cmd_similar(embedder, args) -> int:
    vectors = embedder.embed(SENTENCES)
    print(f"Embedding dimensions: {len(vectors[0])}\n")
    for i, sentence in enumerate(SENTENCES):
        print(f"[{i}] {sentence}")
    print("\nCosine similarity:")
    print("     " + "".join(f"[{j}]   " for j in range(len(SENTENCES))))
    for i, row in enumerate(vectors):
        cells = "".join(f"{impl.cosine(row, other):5.2f} " for other in vectors)
        print(f"[{i}]  {cells}")
    return 0


def cmd_search(embedder, args) -> int:
    by_id, items, terms = load_index(embedder)
    rankings = three_rankings(args.question, embedder, items, terms, args.k)
    print(f"Question: {args.question}  ({len(items)} chunks)\n")
    for mode, ids in rankings.items():
        print(f"{mode}:")
        for position, chunk_id in enumerate(ids, start=1):
            chunk = by_id[chunk_id]
            print(f"  {position}. {chunk.doc_id} / {chunk.section}")
        print()
    return 0


def cmd_compare(embedder, args) -> int:
    from fernhollow.evaluation import load_golden

    by_id, items, terms = load_index(embedder)
    golden = [g for g in load_golden(ROOT / "eval" / "golden.jsonl") if g.expected_docs]
    totals = {mode: {"hit": 0.0, "rr": 0.0} for mode in ("vector", "keyword", "hybrid")}
    wins = {"keyword beats vector": [], "vector beats keyword": []}
    for item in golden:
        rankings = three_rankings(item.question, embedder, items, terms, args.k)
        rank_of = {}
        for mode, ids in rankings.items():
            docs = [by_id[i].doc_id for i in ids]
            first = next((n for n, d in enumerate(docs, 1) if d in item.expected_docs), 0)
            totals[mode]["hit"] += 1 if first else 0
            totals[mode]["rr"] += 1 / first if first else 0
            rank_of[mode] = first or 99
        if rank_of["keyword"] < rank_of["vector"]:
            wins["keyword beats vector"].append(item.id)
        elif rank_of["vector"] < rank_of["keyword"]:
            wins["vector beats keyword"].append(item.id)
    print(f"{len(golden)} answerable golden questions, top {args.k} chunks\n")
    print("| Mode | Hit rate | MRR |\n|---|---|---|")
    for mode, t in totals.items():
        print(f"| {mode} | {t['hit'] / len(golden):.3f} | {t['rr'] / len(golden):.3f} |")
    for label, ids in wins.items():
        print(f"\n{label}: {', '.join(ids) or 'none'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    from _modes import MODES, apply_mode

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["similar", "search", "compare"])
    parser.add_argument("--mode", choices=MODES, default="stub")
    parser.add_argument("--question", default="What does fault code Y-310 mean?")
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args(argv)

    apply_mode(args.mode)
    from fernhollow.config import Settings
    from fernhollow.factory import build_models

    _, embedder = build_models(Settings.from_env())
    commands = {"similar": cmd_similar, "search": cmd_search, "compare": cmd_compare}
    return commands[args.command](embedder, args)


if __name__ == "__main__":
    sys.exit(main())
