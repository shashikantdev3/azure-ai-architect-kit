"""Tasks 05.2 and 05.3: read eval result files like a retrieval engineer.

  python modules/05-advanced-rag/starter/analyse_results.py analyse eval/results/stub.json
  python modules/05-advanced-rag/starter/analyse_results.py compare BEFORE.json AFTER.json

analyse: precision, recall and nDCG at k, then every question put in a failure bucket.
compare: summary metrics side by side; exits with 1 if anything got worse (a release gate).
Expected documents come from the golden file (default eval/golden.jsonl).
Uses your retrieval_quality_starter.py, or solution.py when STARTER_IMPL=solution.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
impl = importlib.import_module(
    "solution" if os.environ.get("STARTER_IMPL") == "solution" else "retrieval_quality_starter"
)


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def expected_docs(golden: str) -> dict[str, list[str]]:
    out = {}
    for line in Path(golden).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["id"]] = row.get("expected_docs", [])
    return out


def cmd_analyse(args) -> int:
    run = load(args.results)
    expected = expected_docs(args.golden)
    answerable = [i for i in run["items"] if i.get("category") != "out_of_scope"]
    k = args.k
    totals = defaultdict(float)
    for item in answerable:
        exp = expected.get(item["id"], [])
        totals["precision"] += impl.precision_at_k(item["retrieved_docs"], exp, k)
        totals["recall"] += impl.recall_at_k(item["retrieved_docs"], exp, k)
        totals["ndcg"] += impl.ndcg_at_k(item["retrieved_docs"], exp, k)
    n = len(answerable) or 1
    print(f"{args.results}: profile {run.get('profile')}, model {run.get('model')}")
    print(f"{len(answerable)} answerable questions, documents at k={k}\n")
    print("| Metric | Value |\n|---|---|")
    for name in ("precision", "recall", "ndcg"):
        print(f"| {name}@{k} | {totals[name] / n:.3f} |")

    buckets: dict[str, list[str]] = defaultdict(list)
    for item in run["items"]:
        buckets[impl.failure_bucket(item)].append(item["id"])
    print("\n| Bucket | Count | Questions |\n|---|---|---|")
    for name in impl.BUCKETS:
        ids = buckets.get(name, [])
        shown = ", ".join(ids) if name != "ok" else ""
        print(f"| {name} | {len(ids)} | {shown} |")
    return 0


def cmd_compare(args) -> int:
    before, after = load(args.before)["summary"], load(args.after)["summary"]
    print("| Metric | Before | After |\n|---|---|---|")
    for metric in sorted(set(before) | set(after)):
        print(f"| {metric} | {before.get(metric, '')} | {after.get(metric, '')} |")
    worse = impl.regressions(before, after, args.tolerance, args.cost_tolerance)
    if worse:
        print("\nWorse: " + "; ".join(f"{m} {b} -> {a}" for m, b, a in worse))
        return 1
    print("\nNothing got worse beyond the tolerance.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("analyse")
    a.add_argument("results")
    a.add_argument("--golden", default=str(ROOT / "eval" / "golden.jsonl"))
    a.add_argument("--k", type=int, default=4)
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--tolerance", type=float, default=0.02, help="Quality, absolute")
    c.add_argument("--cost-tolerance", type=float, default=0.2, help="Latency/tokens, relative")
    args = parser.parse_args(argv)
    return cmd_analyse(args) if args.command == "analyse" else cmd_compare(args)


if __name__ == "__main__":
    sys.exit(main())
