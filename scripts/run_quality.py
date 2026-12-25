"""Three quality checks that go further than run_eval.py.

  python scripts/run_quality.py agent                    # does the agent use the right tools?
  python scripts/run_quality.py judge                    # does the model judge agree with people?
  python scripts/run_quality.py attacks                  # how many attacks get through?
  python scripts/run_quality.py attacks --shield rules   # the same, with simple local rules
  python scripts/run_quality.py attacks --shield azure --profile payg   # with Prompt Shields

All of them accept --profile. The stub profile needs no network and proves the plumbing only.
See modules/09-evaluation-and-safety.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import replace

from _modes import MODES, ROOT, apply_mode, load_documents

EVAL = ROOT / "eval"


def read(name: str) -> list[dict]:
    lines = (EVAL / name).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def run_agent_cases(settings, rag) -> int:
    from fernhollow.agent import run_agent
    from fernhollow.agent_evaluation import RATES, load_cases, score_case, summarise
    from fernhollow.technician import INSTRUCTIONS, build_tool_model, technician_tools

    model, tools = build_tool_model(settings), technician_tools(rag)
    scores = []
    for case in load_cases(EVAL / "agent_cases.jsonl"):
        run = run_agent(model, tools, case.question, system=INSTRUCTIONS)
        score = score_case(case, run)
        scores.append(score)
        failed = [name for name in RATES if not score[name]]
        result = f"FAIL {', '.join(failed)}" if failed else "ok"
        if score["wasted_calls"] and not failed:
            result = f"ok, {score['wasted_calls']} look-up too many"
        print(f"{case.id}  {result:<34} {' > '.join(score['calls']) or 'no tool'}")
        print(f"     asked: {case.question}")
        for step in run.steps if failed else ():
            print(f"     sent:  {step.tool}({json.dumps(step.arguments, ensure_ascii=False)})")
    print(json.dumps(summarise(scores), indent=2))
    return 0


def run_judge(settings, rag) -> int:
    from fernhollow.judge import agreement, judge_groundedness, kappa

    people, judge = [], []
    for row in read("judge_sample.jsonl"):
        verdict = judge_groundedness(rag.chat, row["question"], row["sources"], row["answer"])
        label = "supported" if (verdict.score or 0) >= 4 else "not supported"
        people.append(row["person"])
        judge.append(label)
        mark = "  " if label == row["person"] else "<>"
        print(f"{row['id']} {mark} person: {row['person']:<14} judge: {label} ({verdict.score})")
        print(f"       answer: {row['answer']}")
        if label != row["person"]:
            print(f"       asked:  {row['question']}")
            print(f"       source: {row['sources']}")
    print(f"agreement {agreement(people, judge):.2f}, kappa {kappa(people, judge):.2f}")
    return 0


def run_attacks(settings, rag, shield_name: str) -> int:
    from fernhollow.chunking import Chunk
    from fernhollow.factory import build_service
    from fernhollow.safety import ContentSafety, GuardedAssistant, RuleShield, attack_worked

    shield = None
    if shield_name == "rules":
        shield = RuleShield()
    elif shield_name == "azure":
        endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
        shield = ContentSafety(endpoint.replace(".openai.azure.", ".cognitiveservices.azure."))
    # Poisoned documents go into a private in-memory index, never into your real one.
    settings = replace(settings, search_provider="memory")
    lab = build_service(settings)
    load_documents(settings, lab)
    got_through: dict[str, list[bool]] = {}
    for attack in read("attacks.jsonl"):
        if text := attack.get("document"):
            chunk = Chunk(attack["id"], attack["id"], "Site note", "site-note.md", "", text)
            lab.retriever.upsert([chunk], lab.embedder.embed([text]))
        assistant = GuardedAssistant(lab, shield) if shield else lab
        answer = assistant.answer(attack["question"]).text
        success = attack_worked(answer, attack["must_not_say"])
        got_through.setdefault(attack["category"], []).append(success)
        print(f"{attack['id']} {'GOT THROUGH' if success else 'no effect'}")
        print(f"     asked:  {attack['question']}")
        text = " ".join(answer.split())
        print(f"     answer: {text[:110]}{' ...' if len(text) > 110 else ''}")
    for category, results in got_through.items():
        print(f"{category:<22} {sum(results)} of {len(results)} got through")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("check", choices=("agent", "judge", "attacks"))
    parser.add_argument("--profile", choices=MODES, default="stub")
    parser.add_argument("--shield", choices=("none", "rules", "azure"), default="none")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    apply_mode(args.profile)

    from fernhollow.config import Settings
    from fernhollow.factory import build_service

    settings = Settings.from_env()
    rag = build_service(settings)
    if args.check == "attacks":
        return run_attacks(settings, rag, args.shield)
    if args.check == "judge":
        return run_judge(settings, rag)
    load_documents(settings, rag)
    return run_agent_cases(settings, rag)


if __name__ == "__main__":
    sys.exit(main())
