## What this PR does

<!-- One or two sentences. If it solves a challenge, name it, for example "Solves C04.2". -->

Closes #

## Type

- [ ] Challenge solution (one challenge per PR)
- [ ] Bug fix
- [ ] Docs
- [ ] New task, module or challenge idea
- [ ] Infra or CI

## Evidence

<!-- Paste what proves it works: test output, eval scores before and after, a screenshot. -->

## Checklist

- [ ] **Cost label:** every new task or challenge has a `**Cost:**` line (CI checks this).
- [ ] **Cost of this change:** I wrote below which profile I tested on and what it cost me (approx).
- [ ] **No secrets:** no keys, connection strings or tokens. Azure access uses managed identity or Entra ID.
- [ ] **Tests:** `python scripts/check.py` passes on my machine.
- [ ] **Eval:** if I changed retrieval, prompts or models, I ran the eval and pasted the scores.
- [ ] **Teardown:** if I deployed to Azure, I ran `azd down --force --purge` and checked nothing is left.
- [ ] **Docs:** I updated the module README, diagram, `docs/costs.md` or ADRs if my change affects them.
- [ ] **No exercise answers:** the `starter` files do not hold my own answers.
- [ ] **Scope:** this PR does one thing.

Tested on profile: <!-- local / free / payg / secure / not deployed -->
Approximate cost: <!-- for example "0 USD (local)" or "about 0.40 USD of tokens" -->
