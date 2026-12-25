# Module 05: Better search, measured

- **You will build:** scores for a search, a list that says why each question failed, and a gate that stops a worse version.
- **Time:** about 2.5 hours. Little time? Do tasks 05.2 and 05.3 (40 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#finding-answers-modules-01-to-05).

## The idea in plain English

You ask a librarian about gearbox oil. They bring you four books. How good was that?

- **Precision:** how many of the four were useful?
- **Recall:** how many of the useful books in the library did they bring?
- **nDCG:** were the useful ones on top of the pile?

Now an answer is wrong. Do not repair anything yet. First ask **why**. Was the right page not found? Was it far down? Was it there, and the model overlooked it? Or was there no answer at all, and the app should have said "I don't know"? Each of these needs another repair. So you sort all the failures first, and then you repair the largest group.

At the end comes the most useful habit in this kit: **measure before, change one thing, measure after.** If something got worse, the new version does not go out.

## What changes in Fernhollow Assist

You build the tools that tell you whether a change to the app helped.

```mermaid
flowchart LR
    q[37 test questions] --> a[app] --> r[(results)]
    r --> b[sort the failures] --> f[change one thing] --> a
    r --> g{worse than<br/>before?}
    g -->|yes| s([stop])
    g -->|no| o([release])
```

## Tasks

### Task 05.1: Write the scores

**Cost:** Local | **Time:** 60 min

Open `modules/05-advanced-rag/starter/retrieval_quality_starter.py`. The reference answer is `solution.py`; try first. Each function has its formula and an example in the file. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. The scores.** Write `precision_at_k` and `recall_at_k`. The letter `k` is the number of results that you look at. Our app takes 4.

```bash
pytest modules/05-advanced-rag/starter -x -k "precision or recall"
```

**B. The reason.** Write `failure_bucket`.

```bash
pytest modules/05-advanced-rag/starter -x -k "bucket"
```

**C. The gate.** Write `regressions`. It lists everything that got worse.

```bash
pytest modules/05-advanced-rag/starter -x -k "regressions"
```

**Check it worked:** all three commands say `2 passed`.

<details>
<summary>Extra, if you like formulas: nDCG</summary>

Write `ndcg_at_k`, the last function in the file. A right result in position 1 counts 1, in position 2 it counts 0.63, in position 3 it counts 0.5. The logarithm in the formula does only this: a later position counts less.

```bash
pytest modules/05-advanced-rag/starter -x -k "ndcg"
```

</details>

You want to do the other tasks first? You can. For every function that is not written yet, the script uses the reference answer and tells you so.

### Task 05.2: Sort the failures

**Cost:** Local | **Time:** 20 min

1. The kit has a saved run of all 37 questions with the stand-in. Sort it:

   ```bash
   python modules/05-advanced-rag/starter/analyse_results.py analyse eval/results/stub.json
   ```

   At the end you see the groups. These have something in them:

   | Group | Count | What it means |
   |---|---|---|
   | `ok` | 23 | Right document, right facts, or a correct "I don't know" |
   | `retrieval_miss` | 4 | The right document was not found |
   | `facts_missing` | 7 | The document was there, but the answer misses the fact |
   | `missed_refusal` | 3 | The app should have said "I don't know" |

2. Look at one question from each group. Its text is in `eval/golden.jsonl`, for example `q21`, `q04` and `x06`. Copy the whole question and ask it: `python scripts/show_trace.py --sources "the question"`.
3. Which group is the most dangerous one for a technician? Which one would you repair first?

<details>
<summary>One answer</summary>

The most dangerous one is `missed_refusal`. For `x06`, about the wind speed right now, the app answers with a sentence about something else, and it names a source. The answer looks right, and it is wrong.

`facts_missing` is the largest group, but here the reason is the stand-in: it copies two sentences and does not write. A real model will do better. So I would begin with the search, `retrieval_miss`, and measure again with a real model.

</details>

**Check it worked:** your four numbers are the same, and you have looked at one question from three groups.

### Task 05.3: Change one setting

**Cost:** Local | **Time:** 20 min

The app throws away pieces with less than 0.2 points. Is 0.2 a good limit? Try no limit at all, and a strict one.

1. Run the test twice. In PowerShell:

   ```powershell
   $env:MIN_RETRIEVAL_SCORE = "0.0";  python scripts/run_eval.py --profile stub --label none
   $env:MIN_RETRIEVAL_SCORE = "0.35"; python scripts/run_eval.py --profile stub --label strict
   Remove-Item Env:MIN_RETRIEVAL_SCORE
   ```

   In bash, put the variable in front: `MIN_RETRIEVAL_SCORE=0.35 python scripts/run_eval.py ...`. The last line of each run says where the file is.
2. Sort the failures of both files, as in task 05.2. You should get this:

   | | No limit | 0.2 | 0.35 |
   |---|---|---|---|
   | `ok` | 22 | 23 | 19 |
   | `retrieval_miss` | 2 | 4 | 11 |
   | `missed_refusal` | 4 | 3 | 2 |

   The other groups are not in this table.
3. Now use the **gate**, the check that stops a worse version. Compare the saved run with the strict one. Put your own file name in:

   ```bash
   python modules/05-advanced-rag/starter/analyse_results.py compare eval/results/stub.json eval/results/stub-DATE-strict.json
   ```

   The last line begins with `Worse:`. In an automatic pipeline, this stops the release.

<details>
<summary>What do you learn from the table?</summary>

A strict limit gives fewer wrong answers to impossible questions, and it hides many right pages. With no limit, it is the other way round. You cannot have both with this one setting.

0.2 has the most `ok`, but only one more than no limit. One question of 37 is no proof. And with another embedding model you must test again.

</details>

**Check it worked:** your table is the same, and the last line of the gate begins with `Worse:`.

### Task 05.4: Ask like a real person

**Cost:** Local | **Time:** 30 min

The 37 questions were written by somebody who knows the manuals. Technicians on a phone write differently.

1. Copy `eval/golden.jsonl` to `eval/hard.jsonl`.
2. Add four questions at the end, one line for each. Every question needs an `id` of its own. For example:

   ```json
   {"id": "h01", "question": "how often gerbox oil?", "expected_docs": ["gearbox-oil-change"], "must_include": ["30 months"]}
   ```

   Use only facts from `data/docs`:
   - one with a typing mistake in the most important word,
   - one that asks two things at once,
   - one with a word that the manuals never use,
   - one about a turbine that Fernhollow does not have: `"category": "out_of_scope"`, `"expected_docs": []`.

   In `must_include`, write the words that a right answer must contain. Without them, the script cannot see that a fact is missing.
3. Run and sort them:

   ```bash
   python scripts/run_eval.py --profile stub --label hard --golden eval/hard.jsonl
   python modules/05-advanced-rag/starter/analyse_results.py analyse eval/results/stub-DATE-hard.json --golden eval/hard.jsonl
   ```

   If you forgot a comma or a quotation mark, the first command names the line and stops.

**Check it worked:** you know which of your four questions fail, and in which group. All four? That is normal, and it is a good reason to collect real questions before you go live.

## Check yourself

1. One document is right, and the search returns four. What is the best possible precision?
2. The new version is better in six numbers and worse in one. Does it go out?
3. An expensive re-sorting step looks at the best 50 results. Can it find a page that is not among them?

<details>
<summary>Answers</summary>

1. 1 of 4, so 0.25. That is why you never look at precision alone.
2. A person has to decide that. The gate makes sure that somebody looks.
3. No. It only changes the order. This step is called **semantic ranker** in Azure; the [second part](in-azure.md) tries it.

</details>

## Common mistakes

- **Changing the prompt when the page was never found.** Sort the failures first.
- **Changing three things at once.** You will not know which one helped.
- **Calling a version better because of one good answer.** Compare all questions.

## Clean up

Delete your own files in `eval/results`, and `eval/hard.jsonl`, or keep them for yourself. Three files in `eval/results` belong to the kit: `stub.json` and the two with `C04.1` in the name. Do not put them into a pull request, unless a [challenge](CHALLENGES.md) asks for them.

## Next

- **Go on:** in [module 06](../06-tools-and-agents/README.md) the assistant gets tools. It looks up a turbine before it answers.
- **With Azure or a real model:** [search with Azure AI Search](in-azure.md).
- **For your second visit:** the [architect page](architect-depth.md), about better order in Azure, search by an agent, and what they cost. It also has an optional task, 05.6.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
