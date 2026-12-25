# Module NN: Title

> Copy this folder to `modules/NN-short-name/`, then replace every placeholder. CI checks the labelled lines, so keep their exact format.

- **You will build:** one sentence on what exists at the end that did not exist before.
- **Time:** about N hours. Little time? Do tasks NN.1 and NN.2 (N minutes).
- **Cost:** nothing, or what the optional Azure task costs.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md).
- **You do not write code?** A link to the stop of this topic in the [route without code](../without-code.md), if there is one.

## The idea in plain English

Two or three short paragraphs. Begin with a real situation at Fernhollow, or with an everyday comparison. Explain each new word where you use it first, and add it to `docs/glossary.md`.

## What changes in Fernhollow Assist

```mermaid
flowchart LR
    a[Existing part] --> b[New part added in this module]
```

## Tasks

### Task NN.1: Short title

**Cost:** Local | **Time:** 15 min

What to do, in numbered steps.

1. Step.
2. Step.

**Check it worked:** the command or observation that proves it, with the expected output.

### Task NN.2: Short title

**Cost:** Pay-as-you-go | **Time:** 30 min

...

## Check yourself

Three short questions, with the answers in a details block.

## Common mistakes

- Mistake, and how to spot it. Three are enough; the others go to the second page.

## Clean up

What to tear down, and the command.

## Next

- **Go on:** the next module, with one sentence about what you do there.
- **With Azure or a real model:** the optional second page, if there is one.
- **For your second visit:** `architect-depth.md`, and what it is about.
- **More to build:** the [challenges](CHALLENGES.md) of this module.

## Tasks that need a real model or Azure

Put them on a page of their own, such as `real-model.md` or `in-azure.md`, and number them last. Then everything on the main page works on every computer and costs nothing.

## The second page: architect-depth.md

What a beginner does not need goes to a page of its own, so that nothing stands between the reader and the tasks: trade-offs, limits, prices, security, when NOT to use this, where to find it in the code, interview questions with short answers, and exam skills. Link to official docs, with their date. [Module 06](../06-tools-and-agents/architect-depth.md) is a good example.

---

## Add a task in 15 minutes

1. Copy a task block above. Number it `### Task NN.M: Title` (next free number).
2. Add `**Cost:**` with one or more of: Local, Free tier, Pay-as-you-go, Secure, Needs licence, Needs admin (join with ` + `), and `**Time:**`.
3. Write numbered steps. Say where to type a command, what the reader should see, and what to do if they see something else. End with a **Check it worked** line.
4. Run `python scripts/check_cost_labels.py` and open a pull request.

Challenges also need `**Difficulty:**` and `**Level:**` (Architect, Senior or Principal); see [CHALLENGES.md](CHALLENGES.md) and [docs/role-levels.md](../../docs/role-levels.md).
