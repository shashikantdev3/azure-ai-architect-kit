"""Plan a maintenance visit with three agents, then let a person approve it.

  python scripts/run_visit.py plan T-07 --by ana       # three agents write a plan
  python scripts/run_visit.py show V-1a2b3c            # read it; the code is at the end
  python scripts/run_visit.py approve V-1a2b3c --by ben --code 1f2e3d4c
  python scripts/run_visit.py publish V-1a2b3c         # put it in the calendar, once
  python scripts/run_visit.py note V-1a2b3c --by ana "Bring two more people"  # change the plan
  python scripts/run_visit.py list

Every command is a new process: the visit is stored in .visits.db (delete it to start again).
`--by` stands in for a real sign-in, which module 11 adds. See modules/07-multi-agent-and-approval.
"""

from __future__ import annotations

import argparse
import sys
import time

from _modes import MODES, apply_mode, load_documents


def print_visit(visit) -> None:
    print(f"\n{visit.id}  turbine {visit.turbine_id}  status: {visit.status}")
    for name, text in visit.findings.items():
        print(f"\n[{name}]\n{text}")
    for blocker in visit.blockers:
        print(f"\nBLOCKED: {blocker}")
    print("\nHistory:")
    for line in visit.history:
        print(f"  {line}")
    if visit.status == "waiting":
        print(f"\nTo decide: approve or reject {visit.id} --by <name> --code {visit.code}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--store", default=".visits.db", help="SQLite file with the visits")
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan")
    plan.add_argument("turbine_id")
    plan.add_argument("--by", required=True)
    plan.add_argument("--profile", choices=MODES, default="stub")
    commands.add_parser("list")
    for name in ("show", "publish"):
        commands.add_parser(name).add_argument("visit_id")
    for name in ("approve", "reject"):
        decision = commands.add_parser(name)
        decision.add_argument("visit_id")
        decision.add_argument("--by", required=True)
        decision.add_argument("--code", required=True)
    note = commands.add_parser("note")
    note.add_argument("visit_id")
    note.add_argument("text")
    note.add_argument("--by", required=True)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    apply_mode(getattr(args, "profile", "stub"))

    from fernhollow.fleet import NotFound
    from fernhollow.workflow import DecisionError, VisitStore, add_note, decide, publish

    store = VisitStore(args.store)
    try:
        if args.command == "plan":
            start = time.perf_counter()
            print_visit(make_plan(store, args.turbine_id, args.by))
            print(f"Planned in {time.perf_counter() - start:.1f} s.")
        elif args.command == "show":
            print_visit(store.get(args.visit_id))
        elif args.command == "list":
            for visit in store.all():
                print(f"{visit.id}  {visit.turbine_id}  {visit.status:<9}  by {visit.requested_by}")
        elif args.command == "publish":
            new = publish(store, args.visit_id)
            print("Added to the calendar." if new else "It was already in the calendar.")
        elif args.command == "note":
            visit = add_note(store, args.visit_id, args.by, args.text)
            print(f"The plan of {visit.id} has changed. Its code is now {visit.code}.")
        else:
            approved = args.command == "approve"
            visit = decide(store, args.visit_id, args.by, approved, args.code)
            print(f"{visit.id} is {visit.status}.")
    except (DecisionError, NotFound) as err:
        print(f"Refused: {err}")
        return 1
    finally:
        store.close()
    return 0


def make_plan(store, turbine_id: str, requested_by: str):
    from fernhollow.config import Settings
    from fernhollow.factory import build_service
    from fernhollow.technician import build_tool_model, technician_tools
    from fernhollow.workflow import plan_visit

    settings = Settings.from_env()
    rag = build_service(settings)
    load_documents(settings, rag)
    tools = technician_tools(rag)
    return plan_visit(store, lambda: build_tool_model(settings), tools, turbine_id, requested_by)


if __name__ == "__main__":
    sys.exit(main())
