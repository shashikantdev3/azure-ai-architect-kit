# Module 01: Models and how to choose one

- **You will build:** a small calculator that turns test results into a choice: quality, speed and price of each model, and the cheapest one that is good enough.
- **Time:** about 2 hours. Little time? Do tasks 01.1 and 01.4 (30 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#finding-answers-modules-01-to-05).

## The idea in plain English

You need somebody for a job. The most experienced person is also the most expensive, and often busy. So you give everybody the same small test, and you take the cheapest one who passes it.

It is the same with AI **models**. Fernhollow Assist asks a model to write each answer. There are large, slow, expensive models and small, fast, cheap ones. Nobody can tell you from a web page which one is good enough for *your* questions. A test can.

The test in this kit is a list of 37 questions with known answers, the **golden set**. The kit asks all of them and counts:

- **Quality:** did it find the right document, and is the answer right?
- **Speed:** how long does a question take?
- **Price:** how many **tokens** does it use? A token is a piece of a word, and models are paid by the token.

## What changes in Fernhollow Assist

The app stays as it is. You learn to measure it.

```mermaid
flowchart LR
    q[37 test questions] --> a[model A]
    q --> b[model B]
    a --> r[quality, speed, price]
    b --> r
    r --> c([cheapest one that<br/>is good enough])
```

## Tasks

### Task 01.1: Give one candidate the test

**Cost:** Local | **Time:** 15 min

1. Run the test with the **stub**, the simple stand-in for a model that you know from module 00:

   ```bash
   python scripts/run_eval.py --profile stub --label first
   ```

   After a few seconds you see a list of numbers, and a new file in `eval/results`.
2. Find these four:

   | Line | In words |
   |---|---|
   | `"hit_rate": 0.871` | For 87 of 100 questions, the right document was found |
   | `"keyword_coverage": 0.699` | The answers contain 70 of 100 facts that they should contain |
   | `"refusal_accuracy": 0.5` | Six questions have no answer in the documents. The app said "I don't know" to half of them |
   | `"p95_latency_ms"` | 95 of 100 questions were faster than this, in milliseconds. Yours differs from ours |

   You do not need the other lines yet. Module 05 explains them.

3. Open the new file in `eval/results` ([how to open a file](../00-setup-and-cost-safety/README.md#open-search-and-undo)) and look for `"id": "q03"`. The question was: "How often must a LOTO card be renewed?" (LOTO, or lockout: a technician puts a lock on the switch before the work starts.) Read the answer. Is it right?

**Check it worked:** your first three numbers are the same as in the table. The answer to `q03` is wrong: it is about cold weather, and it does not say "every 12 months". (The file says `"hit": true` all the same: the right manual was found, but as the second one.) (`avg_prompt_tokens` is 0, because the stub uses no tokens.)

### Task 01.2: Find where the model is chosen

**Cost:** Local | **Time:** 10 min

1. Open `src/fernhollow/config.py` and search for `chat_deployment`. A **deployment** is a model in Azure, switched on under a name that you choose. Here the name is `chat`.
2. Open `infra/main.parameters.json` and search for `gpt`. This file belongs to the setup in Azure, not to the app.

**Check it worked:** the app only knows the name `chat`. Which model stands behind it is written in the Azure setup. So you can change the model without changing the app.

### Task 01.3: Turn tokens into money

**Cost:** Local | **Time:** 60 min

1. Open `modules/01-foundry-and-models/starter/model_choice_starter.py` and write its four functions. Each one is one to five lines. The reference answer is `solution.py`; try first.

   **What you need:** `math.ceil(2.1)` gives 3, it always rounds up. **Cached** tokens are text that the model has just read before, such as the same instructions in every question. They cost less.

   One function is not about money: `peak_tokens_per_minute`. Azure limits how many tokens you may send in a minute, so you need the number for the busiest hour.
2. Run the tests. `-x` stops at the first one that fails, so you see one problem at a time:

   ```bash
   pytest modules/01-foundry-and-models/starter -x
   ```

3. Now a real question. 2,000 technicians ask 10 questions a day, on 22 days a month. A question sends 2,000 tokens and gets 200 back. What does a month cost with gpt-5.4-mini?

   ```bash
   python -c "import sys; sys.path.insert(0, 'modules/01-foundry-and-models/starter'); from model_choice_starter import *; one = request_cost(2000, 200, PRICES['gpt-5.4-mini']); print(one, monthly_cost(2000, 10, one))"
   ```

**Check it worked:** all tests pass. One question costs 0.0024 USD, and a month costs about 1,056 USD. The 10 questions a day are a guess, and the bill grows with them. So measure that number first.

### Task 01.4: Choose

**Cost:** Local | **Time:** 15 min

1. Here are three models. **We invented the numbers for practice.**

   ```bash
   python modules/01-foundry-and-models/starter/compare_results.py --practice
   ```

   ```text
   candidate                   hit    kw  p95 ms  USD/100  USD/month
   large                      0.97  0.93    7400    1.200    5280.00
   medium                     0.97  0.86    2900    0.240    1056.00
   small                      0.97  0.71    1600    0.070     308.00

   Choice: medium
   ```

   `kw` is the share of facts in the answers. Did you skip task 01.3? Then the script says so and uses the reference answer.
2. Before you read on: why not `small`? Why not `large`?
3. The team now asks for more: 90 of 100 facts. Add `--min-keyword-coverage 0.9`. What happens?
4. Add `--max-p95-ms 8000` as well. What did you give up, and what does it cost?

<details>
<summary>Answers</summary>

- `small` misses too many facts. The script asks for at least 0.75.
- `large` is too slow. The script allows 6,000 milliseconds. It also costs five times as much.
- With 0.9, no model passes: `medium` misses facts, and `large` is still too slow.
- With 8,000 milliseconds, the choice is `large`. Technicians now wait up to 7 seconds, and the month costs 5,280 USD instead of 1,056.

</details>

**Check it worked:** you can say in one sentence who should decide between "faster" and "more complete". (Not the script.)

## Check yourself

1. Why do all candidates get the same questions?
2. `hit_rate` is the same for all three models in task 01.4. Why?
3. A model that you use is switched off in six months. What do you do first?

<details>
<summary>Answers</summary>

1. Otherwise you compare the questions and not the models.
2. The search finds the documents before the model starts. A better model cannot repair a bad search. That is modules 03 to 05.
3. Run the same test with possible replacements, now. Models do get switched off, usually about 18 months after they appear.

</details>

## Common mistakes

- **Choosing by reputation.** The largest model can cost five times more and help nobody.
- **Reading three answers and calling it a test.** Use all the questions, every time.
- **Forgetting the busiest hour.** Azure limits the tokens per minute. An average day tells you nothing about Monday at eight.

## Clean up

Delete your file in `eval/results` if you do not want to keep it.

## Next

- **Go on:** in [module 02](../02-prompts-and-structured-outputs/README.md) you make the answers strict enough for a program to read.
- **With Azure or a real model:** [compare real models](real-model.md), on your computer or in Azure.
- **For your second visit:** the [architect page](architect-depth.md), about where data is processed, quotas and prices. It also has an optional task, 01.8.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
