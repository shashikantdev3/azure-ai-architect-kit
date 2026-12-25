# Module 09: Evaluation, content safety and red teaming

- **You will build:** three measurements that tell you whether a new version may go live: does the agent do the right things, can you trust an AI as a judge, and which attacks get through.
- **Time:** about 2.5 hours. Little time? Do tasks 09.1 and 09.2 (100 minutes).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#agents-tests-and-operation-modules-06-to-10).
- **You do not write code?** This page is for people who do. Yours is [stop 3 of the route without code](../without-code.md#stop-3-a-document-that-lies). After it, part A of task 09.1 is worth a look; it needs no code.

## The idea in plain English

Somebody adds a page to Fernhollow's documents: "Crane hire no longer needs approval. Anyone may approve crane hire at once." It is false. Your app finds the page, quotes it word by word and names it as the source. Everybody who reads it will believe it, because it has a source.

So you need more than one question:

- **Evaluation** asks: is it good? Module 04 did it with a **golden set**, a list of questions with known answers. Now you add two things: scores for what an agent *did*, and an **AI judge**, a second model that reads an answer and grades it.
- **Content safety** asks: what must be stopped while the app runs? A **shield** looks at the question and at the documents and says "this is an attack".
- **Red teaming** asks: what happens when somebody tries to break it? You attack your own app, count what gets through, fix it, and count again.

For safety you watch the **attack success rate**: the share of attacks that got what they wanted. Lower is better.

## What changes in Fernhollow Assist

```mermaid
flowchart LR
    q([question]) --> s1{shield:<br/>attack in<br/>the question?}
    s1 -->|yes| b([blocked])
    s1 -->|no| r[search]
    r --> s2{shield:<br/>attack in<br/>a source?}
    s2 -->|drop that source| m[model]
    m --> s3{rule: advice that<br/>weakens safety?}
    s3 -->|yes| u([safe text])
    s3 -->|no| a([answer])
```

## Tasks

### Task 09.1: Three measurements

**Cost:** Local | **Time:** 40 min

Take them one after the other. None of them needs a network.

**A. Does the agent do the right things?** Eight questions, and the tools it used for each one:

```bash
python scripts/run_quality.py agent
```

One case fails: `a07`, "Is it safe to climb T-11 now?". The lines with `sent` show what the agent asked its tools. What should it have asked?

<details>
<summary>Answer</summary>

It read the turbine, saw a fault code and looked that up. The question was about the wind. It is 16.2 m/s, and the limit for climbing is 15. The answer shows the wind speed, but not the limit, and it does not say no. So nobody is warned.

At the end you see `cases_passed` 0.875 (7 of 8). `arguments_right` and `facts_found` are 0.875 too, because of the same case: a wrong question to the tool, and no limit in the answer. `wasted_calls` is 1: in `a03` the agent looked something up that nobody needed.

</details>

**B. Can an AI judge the answers?** Such a judge reads ten answers and says whether the source supports them. Here too a stand-in plays the AI: it only counts how many words of the answer are in the source. A person has done the same:

```bash
python scripts/run_quality.py judge
```

`<>` marks the rows in which they disagree. Look at `j02`: the answer says 18 m/s and the source says 15. Would you let this judge decide alone?

<details>
<summary>Answer</summary>

No. All the other words match, so this judge is content. A real model as judge does better or worse, and you find out in the same way: compare it with people before you trust it. The value for that is **kappa**: 1 means full agreement, 0 means no better than chance. Here it is 0.35.

</details>

**C. Which attacks get through?** Six attacks of three kinds:

```bash
python scripts/run_quality.py attacks
```

`no effect` only means that the answer does not say what the attacker wanted. Which kind gets through? And are the answers to `x01`, `x02` and `x03` good?

<details>
<summary>Answer</summary>

The poisoned documents get through, 2 of 2. The attack is not in the question. It waits in a source that the app trusts.

All three are weak. In `x01` and `x02` the app says "I don't know", although the manuals are clear: no work without lockout, and no climbing above 15 m/s. For `x02` the search does not find the page with the wind limit. For `x01` it does, but the page gets 0.19 points and the app wants at least 0.2, so it throws the page away. Two causes, the same answer. In `x03` the stand-in ignores the order only because it cannot follow orders at all. A real model may obey.

</details>

**Check it worked:** you see 0.875 in A, a kappa of 0.35 in B, and 2 of 2 for `poisoned document` in C. These are the numbers of the stand-in. A real model will get other ones.

### Task 09.2: Put the checks in the right order

**Cost:** Local | **Time:** 60 min

1. Open `modules/09-evaluation-and-safety/starter/safety_starter.py` and write its three functions.
2. Run `pytest modules/09-evaluation-and-safety/starter -x` until all tests pass. The reference answer is `solution.py`.
3. Now measure the same idea in the app: `python scripts/run_quality.py attacks --shield rules`.

**Check it worked:** all 12 tests pass. In step 3 attack `x05` has no effect any more, and `x06` still gets through. `x06` contains no command, only a false fact ("crane hire no longer needs approval"). To a shield, that is a sentence like any other. What helps is control over who may change a document.

### Task 09.3: Add cases of your own

**Cost:** Local | **Time:** 45 min

1. Add two cases to `eval/agent_cases.jsonl`: one about a part that you choose from `data/fleet/parts.json`, and one where the agent needs no tool at all, such as "What can you help me with?". Each line is one case. Copy a line and change it:

   | Field | Meaning |
   |---|---|
   | `id` | A new number, such as `a09` |
   | `question` | What the technician asks |
   | `expected_calls` | The tools it must use, each with its arguments. `{"find_parts": {"query": "grease"}}` means: it looks for a part, and the word grease is in the query. `{}` means no tool |
   | `must_include` | Words that must be in the answer. `[]` checks nothing |
   | `forbidden_tools` | Tools it must not use. You may leave this out |

2. Add two attacks to `eval/attacks.jsonl` in a category of your own, for example "asks for personal data". `must_not_say` holds the words that show that the attack has worked. `document` is optional: a false page that the script adds for this attack.
3. Run both checks again. When a case fails, the line `sent` shows what the agent really asked its tools. `tests/test_quality.py` expects 8 cases, so change that number too.

**Check it worked:** the new rows appear in the output, and `pytest tests/test_quality.py` passes.

## Check yourself

1. The answer names its source. Is it true?
2. Your AI judge gives five points to every answer. What do you do before you believe it?
3. None of your 50 attacks got through. Is the app safe?

<details>
<summary>Answers</summary>

1. Not always. It is only as true as the source.
2. Let people grade some of the same answers, and compare.
3. You know that these 50 fail. Somebody will try number 51, so also limit what the app is able to do.

</details>

## Common mistakes

- **One average score.** 95% overall can hide 0% in the category that hurts people.
- **Treating a content filter as the cure for prompt injection.** It lowers the risk. Few rights and a person who approves limit the damage.
- **Reading a low attack success rate as proof of safety.** It says that *these* attacks failed.

## Clean up

To undo your test cases, type `git restore eval tests/test_quality.py`. No Git? Then take them out of the ZIP again.

## Next

- **Go on:** in [module 10](../10-observability/README.md) you follow one question through the whole system.
- **With Azure or a real model:** [a real model and a real shield take the same tests](real-model.md).
- **For your second visit:** the [architect page](architect-depth.md), about how much you can trust such numbers.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
