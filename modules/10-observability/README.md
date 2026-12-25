# Module 10: Observability and tracing

- **You will build:** a view into a single question, step by step with times, and an error budget that tells you when to stop releasing.
- **Time:** about 2 hours. Little time? Do tasks 10.1 and 10.2 (45 minutes).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#agents-tests-and-operation-modules-06-to-10).
- **You do not write code?** This page is for people who do. Yours is [stop 4 of the route without code](../without-code.md#stop-4-why-was-it-slow). It has the same exercises as the tasks 10.1 and 10.2.

## The idea in plain English

You order a parcel and it arrives three days late. "It was late" does not help you. The tracking page does: packed in one hour, two days in the sorting centre, one hour in the van. Now you know whom to call.

A **trace** is the tracking page of one question. Each step is a **span**: a name, a start, an end, and a few facts. With a trace you can answer "why was this answer slow, wrong or empty?" without guessing.

A trace is one kind of **telemetry**, the data that a program reports about itself. Two other kinds work next to it. A **metric** is a number over time, such as requests per minute; you put alerts on metrics. A **log** is a line of text written by the code. The metric tells you that something is wrong. Then you open a trace and see in which step.

## What changes in Fernhollow Assist

```mermaid
flowchart LR
    q([question]) --> api[one question<br/>with its total time]
    api --> e[embed question]
    api --> s[search index]
    api --> w[write answer]
```

A small script prints this for you. In Azure the same data goes to a service that keeps it; that is in the optional [second part](in-azure.md).

## Tasks

### Task 10.1: See inside one question

**Cost:** Local | **Time:** 15 min

1. Ask a question and look at its trace:

   ```bash
   python scripts/show_trace.py "What is the wind speed limit for climbing the tower?"
   ```

2. Read the tree. The first line is the whole question; the lines below it are the steps:
   - `embed question` turns the question into numbers, so that it can be compared with the texts (module 03).
   - `search index` finds the best pieces of text. `hits=4` means that it found four.
   - `write answer` is the model.

   Below the tree you see the answer. It names the limit, 15 m/s. The sentence about cables after it does not belong there: the stand-in copies sentences that share words with the question.
3. Ask something the documents do not cover: `"Give me a pizza recipe"`. Which step is missing now, and why does that save money?
4. Now ask `"Who won the football match?"`. The documents do not cover this either. Why is the step back?

<details>
<summary>Answers</summary>

The search always brings its four best pieces of text (`hits=4`). For the pizza, all four are below the minimum score, so the app throws them away. It answers "I don't know" without calling the model. The model is the part that costs money, so this answer is free. For the football match, a few pieces share words with the question and pass. The app sends them to the model, and the model has to say "I don't know". The user reads the same sentence, but the second one cost money.

</details>

**Check it worked:** you see `embed question`, `search index` and `write answer` with their times. Your times differ from run to run.

### Task 10.2: Three puzzles

**Cost:** Local | **Time:** 30 min

Something is wrong in each puzzle. Use only the trace, not the code.

```bash
python scripts/show_trace.py --puzzle 1 "What is the wind speed limit for climbing the tower?"
```

1. Run puzzles 1, 2 and 3 with the same question.
2. For each, write one sentence: which step, what is wrong, and what you would check next.
3. Compare with the answers below.

<details>
<summary>Answers</summary>

1. `search index` takes 1.5 seconds and everything else is fast. A bigger model would not help. Check the search service: is it too small, too busy, or far away?
2. `write answer` is missing although the search found four hits. The app threw all of them away, so the minimum score is too high. Users see "I don't know".
3. The same two steps repeat six times. The answer is right, so users do not complain, but you pay for six searches and wait for them. Look for a loop or a retry in the code.

</details>

**Check it worked:** you found all three without opening a source file.

### Task 10.3: From records to a decision

**Cost:** Local | **Time:** 60 min

A **service level objective** (SLO) is a promise you make to yourself, such as "99% of questions get an answer". The **error budget** is the other 1%: the failures you may have. When it is used up, you stop releasing features and repair.

1. Open `modules/10-observability/starter/slo_starter.py` and write its four functions.
2. Run `pytest modules/10-observability/starter -x` until all tests pass. The reference answer is `solution.py`.

**Check it worked:** all 14 tests pass, and you can say why a question stopped by the safety filter is not a failure of the app.

## Check yourself

1. An answer took eight seconds. Where do you look first: metric, trace or log?
2. The app says "I don't know". Is that an error?
3. The error budget is used up, and a new feature is ready. What now?

<details>
<summary>Answers</summary>

1. In the trace. It shows which step took the time.
2. No. It can be the right answer. Count it separately.
3. You repair first, and release the feature later.

</details>

## Common mistakes

- **An average for latency.** Nine fast answers hide one that took 30 seconds.
- **Counting "I don't know" as an outage.** It is a quality signal; track it separately.
- **A dashboard with 40 charts.** Nobody looks at it. Start with the five measures on the [architect page](architect-depth.md).

## Clean up

Nothing stays behind.

## Next

- **Go on:** in [module 11](../11-identity-and-security/README.md) you decide who may talk to what, and over which network.
- **With Azure or a real model:** [read the same data in Azure](in-azure.md).
- **For your second visit:** the [architect page](architect-depth.md), about what to measure first, and what it costs to store it.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
