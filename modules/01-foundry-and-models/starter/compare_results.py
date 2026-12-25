"""Tasks 01.4, 01.5 and 01.7: compare models and pick one with numbers.

  python modules/01-foundry-and-models/starter/compare_results.py --practice
  python modules/01-foundry-and-models/starter/compare_results.py \
      eval/results/payg-2026-12-06-mini.json:gpt-5.4-mini \
      eval/results/payg-2026-12-06-nano.json:gpt-5.4-nano

Each argument is  <result file>:<price name from PRICES>. Uses your functions from
model_choice_starter.py. For one that you have not written yet, it uses the reference
answer and says so.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from _starter import load_starter

impl = load_starter(HERE, "model_choice_starter")

# Invented for practice. No real model was measured for these numbers.
PRACTICE = [
    {
        "name": "large",
        "hit_rate": 0.97,
        "keyword_coverage": 0.93,
        "p95_latency_ms": 7400,
        "cost_per_question": 0.012,
    },
    {
        "name": "medium",
        "hit_rate": 0.97,
        "keyword_coverage": 0.86,
        "p95_latency_ms": 2900,
        "cost_per_question": 0.0024,
    },
    {
        "name": "small",
        "hit_rate": 0.97,
        "keyword_coverage": 0.71,
        "p95_latency_ms": 1600,
        "cost_per_question": 0.0007,
    },
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", nargs="*", help="result.json:price-name")
    parser.add_argument("--practice", action="store_true", help="Three invented models")
    parser.add_argument("--min-hit-rate", type=float, default=0.9)
    parser.add_argument("--min-keyword-coverage", type=float, default=0.75)
    parser.add_argument("--max-p95-ms", type=int, default=6000)
    parser.add_argument("--users", type=int, default=2000)
    parser.add_argument("--questions-per-day", type=float, default=10)
    args = parser.parse_args(argv)

    if not args.results and not args.practice:
        parser.error("name at least one result file, or use --practice")
    candidates = list(PRACTICE) if args.practice else []
    for item in args.results:
        path, _, price_name = item.rpartition(":")
        candidates.append(impl.candidate_from_result(path, impl.PRICES[price_name]))

    print(f"{'candidate':45} {'hit':>5} {'kw':>5} {'p95 ms':>7} {'USD/100':>8} {'USD/month':>10}")
    for c in candidates:
        month = impl.monthly_cost(args.users, args.questions_per_day, c["cost_per_question"])
        print(
            f"{c['name'][:45]:45} {c['hit_rate']:5.2f} {c['keyword_coverage']:5.2f} "
            f"{c['p95_latency_ms']:7d} {c['cost_per_question'] * 100:8.3f} {month:10.2f}"
        )
    choice = impl.choose_model(
        candidates, args.min_hit_rate, args.min_keyword_coverage, args.max_p95_ms
    )
    print("\nChoice:", choice["name"] if choice else "nothing meets the bar; relax it or improve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
