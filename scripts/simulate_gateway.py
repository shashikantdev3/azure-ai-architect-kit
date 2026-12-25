"""Three teams share one model. See what happens without and with limits per team. No Azure.

  python scripts/simulate_gateway.py
  python scripts/simulate_gateway.py --limits
  python scripts/simulate_gateway.py --limits --model gpt-6-luna --minutes 60

See modules/12-ai-gateway-and-cost.
"""

from __future__ import annotations

import argparse
import sys

import _modes  # noqa: F401  (puts src/ on the path)
from fernhollow.gateway import PRICES, Team, simulate

MODEL_TPM = 30_000  # the capacity of the chat deployment in this kit
TEAMS = [
    Team("maintenance", questions_per_minute=5, tokens_per_minute=12_000),
    Team("office", questions_per_minute=2, tokens_per_minute=6_000),
    Team("report-job", questions_per_minute=60, tokens_per_minute=12_000),
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--limits", action="store_true", help="switch the limits per team on")
    parser.add_argument("--minutes", type=int, default=30)
    parser.add_argument("--model", choices=PRICES, default="gpt-5.4-mini")
    args = parser.parse_args()

    results = simulate(TEAMS, MODEL_TPM, args.minutes, args.limits, args.model)
    print(f"{args.model}, {MODEL_TPM:,} tokens a minute, limits {'ON' if args.limits else 'OFF'}\n")
    print(f"{'team':<12} {'asked':>6} {'answered':>9} {'share':>6} {'no: gateway':>12} ", end="")
    print(f"{'no: model':>10} {'USD':>7}")
    for r in results:
        share = r.answered / r.asked
        print(f"{r.team:<12} {r.asked:>6} {r.answered:>9} {share:>6.0%} ", end="")
        print(f"{r.stopped_by_gateway:>12} {r.stopped_by_model:>10} {r.usd:>7.2f}")
    print(f"\ntotal {sum(r.usd for r in results):.2f} USD in {args.minutes} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
