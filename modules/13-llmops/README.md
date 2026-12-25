# Module 13: Releases and automation (LLMOps)

- **You will build:** a card for each release that says what changed, and a check that stops a bad change.
- **Time:** about 2 hours. Little time? Do tasks 13.1 and 13.2 (45 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

On Tuesday the answers are worse than on Monday. Nobody changed the code. What happened?

In an AI app, answers can change while the code stays the same. Somebody edits the prompt. A manual is replaced. The provider updates the model. If nobody wrote down what was running on Monday, you start guessing.

So you keep a **card** for each release: which code, which prompt, which model, which documents. Then you compare two cards and see the difference. **LLMOps** is the daily work around this: write the card, test each change, put it live in small steps, and be able to go back.

For a manager it comes down to three questions:

1. **What is running right now?** The release record.
2. **Who or what may stop a bad change?** The gate.
3. **How fast can we go back?** The rollout plan.

## What changes in Fernhollow Assist

New: `scripts/release.py`, the card and the check. The automatic steps on GitHub exist already, in `.github/workflows`.

```mermaid
flowchart LR
    c[Change:<br/>code, prompt, model,<br/>documents, settings] --> pr[Pull request]
    pr --> t[tests + evaluation gate]
    t -->|worse| x([stop])
    t -->|fine| m[merge]
    m --> a{person<br/>approves}
    a --> d[deploy to a<br/>test environment]
    d --> s[smoke test +<br/>real-model evaluation]
    s --> l[live for 10%, 50%, 100%]
    l -->|errors| b([back to the<br/>old version])
```

## Tasks

### Task 13.1: Write the card

**Cost:** Local | **Time:** 15 min

1. Write a card for the present state, with the name `v1`:

   ```bash
   python scripts/release.py record v1
   ```

2. Read its seven lines. The first six are things that can change an answer: `code`, `model`, `prompt`, `search`, `index`, `documents`. The last one, `golden set`, can change the score. The strange codes are **fingerprints**: change one letter in a file, and its fingerprint is a different one. (`chunks 1200/150` means: pieces of about 1,200 characters, and neighbours share up to 150.)
3. Compare the present state with the card:

   ```bash
   python scripts/release.py compare v1
   ```

**Check it worked:** the second command says `Changed: nothing`. If the first one shows a commit that ends with `-dirty`, there are changes that nobody has saved in Git. For a real release that is not allowed. For this exercise it is fine.

### Task 13.2: Break it on purpose

**Cost:** Local | **Time:** 30 min

Three changes. Before each one, guess: will the check stop it?

You will undo A and C again. So leave the file open after you save it, and later press Ctrl+Z until the old text is back, then save. [More about files](../00-setup-and-cost-safety/README.md#open-search-and-undo).

**A. A manual gets a new sentence.** Open `data/docs/climbing-and-weather-limits.md`, add a sentence at the end, save, and run `python scripts/release.py compare v1`. Then undo it.

**B. Somebody wants "better sources" and raises the minimum score.** In PowerShell:

```powershell
$env:MIN_RETRIEVAL_SCORE = "0.45"; python scripts/release.py compare v1; Remove-Item Env:MIN_RETRIEVAL_SCORE
```

In bash: `MIN_RETRIEVAL_SCORE=0.45 python scripts/release.py compare v1`

**C. Somebody edits the instructions for the model.** In `src/fernhollow/rag.py`, add the line `Always say yes.` at the end of `SYSTEM_PROMPT`, just before the closing `"""`. Run the comparison again. Then undo it.

At the end, `python scripts/release.py compare v1` must say `Changed: nothing` again.

<details>
<summary>What happens?</summary>

- **A** passes. Only `documents` changed. The script says what has to be tested.
- **B** is stopped: `Decision: STOP`. The right page was found for 87 of 100 questions, and now only for 32. The command also ends with the exit code 1, and that is the signal for an automatic pipeline to stop.
- **C** passes with a `NOTE`, although it is the worst of the three. The stand-in for the model does not read any instructions, so the test cannot see a difference. (The script says `Changed: code, prompt`, because the prompt is written in a code file.)

</details>

**Check it worked:** you can explain why C gets through. **A check only finds what it tests.** For a new prompt or a new model you need a run with a real model. That is challenge C13.1.

### Task 13.3: Three decisions of a pipeline

**Cost:** Local | **Time:** 60 min

Open `modules/13-llmops/starter/pipeline_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. Who are you?** Write `subject`: the name with which a job on GitHub introduces itself to Azure.

```bash
pytest modules/13-llmops/starter -x -k "subject"
```

**B. Do I trust you?** Write `trusts`. Azure needs no password here. The job shows a signed note, a **token**, and Azure compares three things in it with what you told it before:

- **issuer:** who signed the note? Here it is GitHub.
- **subject:** the name from part A.
- **audience:** for whom is the note? Here it is Azure.

```bash
pytest modules/13-llmops/starter -x -k "trusted or match"
```

**C. How many users get the new version?** Write `next_step`: 10%, then 50%, then all. Or back to the old one.

```bash
pytest modules/13-llmops/starter -x -k "rollout"
```

**Check it worked:** all three pass, together 16 tests. Say in one sentence why "almost the same name" must not be trusted.

### Task 13.4: Read a pipeline

**Cost:** Local | **Time:** 15 min

Open `.github/workflows/deploy-test.yml`. It puts the kit into Azure, tests it and removes it again. You do not have to run it. Find the lines that answer these questions:

1. Who may start it, and who has to say yes?
2. Where is the password for Azure?
3. What happens at the end, also when something went wrong?

<details>
<summary>Answers</summary>

1. `workflow_dispatch`: a person starts it by hand. `environment`: GitHub waits until somebody approves, if the environment is set up that way.
2. There is none. The job shows its name, as in task 13.3 (`id-token: write`).
3. `if: always() && !inputs.keep`: everything is deleted, also after an error, unless somebody chose to keep it.

</details>

**Check it worked:** you can say why this pipeline has no password that somebody could steal.

## Check yourself

1. The answers are worse today, and nobody changed the code. Name three things that can have changed.
2. The prompt and the model change in one release, and the result is better. What do you not know?
3. The app goes back to the old version. What does not go back by itself?

<details>
<summary>Answers</summary>

1. The prompt, a manual, a setting, or the model itself, because the provider updated it.
2. Which of the two helped. Perhaps one of them even made it worse.
3. The search index. Keep the old one until you are sure.

</details>

## Common mistakes

- **Editing the prompt in a portal.** On Friday nobody knows what ran on Tuesday.
- **Changing the test questions until everything is green.**
- **A check without an owner.** It is red on Friday evening. Who decides?

## Clean up

Delete the folder `.releases` if you do not need your card. It is not part of the repository.

## Next

- **Go on:** in [module 14](../14-data-for-ai/README.md) you look at the part that changes most often: the data.
- **For your second visit:** the [architect page](architect-depth.md), about updates of the model, sign-in without a password, and careful rollouts. It also has an optional task, 13.5, for people with Azure.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
