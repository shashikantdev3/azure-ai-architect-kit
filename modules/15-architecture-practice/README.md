# Module 15: Architecture practice

- **You will build:** a small review of Fernhollow Assist: what breaks, what users see then, and one written decision.
- **Time:** about 2.5 hours. Little time? Do tasks 15.1 and 15.2 (60 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

Before you buy a house, you pay for a survey. At the end you get a list: this is fine, this must be repaired now, this can wait. You decide, because you know your budget.

An architecture review is a survey for a system. Microsoft's **Well-Architected Framework** is such a checklist. It has five parts:

| Pillar | The question behind it |
|---|---|
| **Reliability** | What breaks, who notices, how long until it works again? |
| **Security** | Who could do harm, and what stops them? |
| **Cost optimization** | What do we pay for, and is it worth it? |
| **Operational excellence** | Can we change and run it calmly? |
| **Performance efficiency** | Is it fast enough when everybody uses it? |

Nobody gets full marks in all five. Two **regions** (places in the world where Azure has its buildings) cost more than one. A stricter check makes answers slower. So you choose which weakness you can live with, and you write it down.

## What changes in Fernhollow Assist

A new script, `scripts/failure_drill.py`, breaks one part of the app at a time.

```mermaid
flowchart LR
    r[Review<br/>five pillars] --> g[Gap]
    d[Drill<br/>what really happens] --> g
    n[Numbers<br/>downtime, load, cost] --> g
    g --> q{Decide}
    q --> fix[Fix now]
    q --> later[Later,<br/>with a date]
    q --> accept[Accept,<br/>with a name]
```

## Tasks

### Task 15.1: Argue with a review

**Cost:** Local | **Time:** 25 min

This kit has a review of itself. Here are five lines from it, in short:

| | What was checked | What the review found | Rating |
|---|---|---|---|
| 1 | Keys and passwords | None. Search and models refuse a sign-in with a key | Good |
| 2 | The search is down | The app shows a bare error, and the page says something wrong | Gap |
| 3 | One building of Azure fails | Everything runs in one place, so the app is down | Gap |
| 4 | Speed | Nobody has said how fast an answer must be | Gap |
| 5 | Tricks in a question ("ignore your rules") | The instructions warn the model. There is no filter in front of it | Partial |

1. Is line 1 true? Let the terminal search the Azure files for the setting that switches keys off:

   ```powershell
   Select-String -Path infra\modules\* -Pattern disableLocalAuth
   ```

   On a Mac or Linux: `grep -rn disableLocalAuth infra/modules`
2. Take the lines 2 to 5. Write one sentence for each: what can go wrong, and who is hurt?
3. Decide for each one: fix now, later, or accept.

<details>
<summary>One possible answer</summary>

| Line | What can go wrong | Decision |
|---|---|---|
| 2 | Technicians read the wrong message and call the wrong person | Fix now. It is little work |
| 3 | Nobody can ask for some hours | Accept. The manuals are there as PDF |
| 4 | The app gets slow, and nobody notices | Later. Measure for a month first, then choose a number |
| 5 | Somebody makes the app say something false | Fix now, if the page is open to the internet |

</details>

**Check it worked:** you found `disableLocalAuth: true` in two files, for the search and for the models. At least one of your decisions is "accept", with a reason that a manager would understand.

The [whole review](../../docs/architecture/waf-review.md) is longer and has more technical words. You do not need it for the next tasks.

### Task 15.2: Predict, then break

**Cost:** Local | **Time:** 35 min

1. Five things happen while a technician asks a question. **First write down** what you think they will read, and after how many seconds.

   | What happens | Your guess |
   |---|---|
   | Nothing is broken | |
   | The model is too busy | |
   | No connection to the model | |
   | Search has an outage | |
   | Search works, and the index is empty | |

2. Run the drill. The app is real, only the network behind it is fake.

   ```bash
   python scripts/failure_drill.py
   ```

   Each case shows a **status**, the number that a web server sends back. 200 means "here is your answer", 429 "too many calls", 500 "something in the app went wrong", and 503 "not available now".

3. Compare. Which result is the most dangerous one? Take a minute before you open the answer.

<details>
<summary>The most dangerous one</summary>

The empty index. There is no error, no alarm, and status 200. The technician reads "I don't know. The Fernhollow documents I can search do not cover that question" and believes that no safety rule exists.

The two failures with status 500 are ugly: the page says "Could not reach the API", although the API is running. But somebody will call. A wrong answer that looks right is worse than an error. Repairing these gaps is challenge C15.2.

</details>

**Check it worked:** you compared all five guesses with the drill. Was one of them wrong? That is normal, and it is why teams run drills.

### Task 15.3: Four numbers behind a design

**Cost:** Local | **Time:** 50 min

Open `modules/15-architecture-practice/starter/design_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. A chain.** Write `in_a_row`: the app needs three services at the same time. Then `minutes_down`: how long may it be down in a month?

```bash
pytest modules/15-architecture-practice/starter -x -k "chain or nothing or downtime"
```

**B. Two of everything.** Write `two_regions`. Does a second copy in another part of the world help?

```bash
pytest modules/15-architecture-practice/starter -x -k "region"
```

**C. Monday at eight.** Write `tokens_per_minute`: the load in the busiest hour.

```bash
pytest modules/15-architecture-practice/starter -x -k "load"
```

Now use them for Fernhollow. This command opens Python with your functions in it:

```bash
python -i modules/15-architecture-practice/starter/design_starter.py
```

You see `>>>`. Type `in_a_row([0.99, 0.99])` and press Enter. That is a chain of two services that promise 99% each, and you see about `0.98`. To leave, type `exit()`.

1. Azure promises 99.95% for the app, 99.9% for the search and 99.9% for the model. What can Fernhollow promise at most?
2. Now two regions, with a front door that promises 99.99%. What is possible then?
3. 300 technicians ask 10 questions a day, with about 2,150 tokens each. 20% of the questions come in one hour. The limit of the model is 30,000 tokens a minute. Is that enough?

<details>
<summary>Answers</summary>

1. 99.75%, or about 108 minutes in 30 days. Three good promises in a row make a weaker one.
2. 99.989%, or about 5 minutes in 30 days. On paper only: a mistake in your own app is in both regions.
3. The average is 21,500 tokens a minute. That is 10 questions, and the limit has room for 13 (30,000 / 2,150). It looks fine. But 10 is only the average, because people do not ask evenly. In about one minute of seven, more than 13 questions come. (We calculated that with the Poisson distribution, for questions that come at random. You do not need it here.) In those minutes, somebody reads "The model is busy". So the honest answer is: enough on average, and too little for the busy minutes.

</details>

**Check it worked:** the three commands pass, together 9 tests, and your three numbers are 99.75%, 99.989% and 21,500.

### Task 15.4: Write one decision

**Cost:** Local | **Time:** 45 min

An **architecture decision record** (ADR) is one page that says what you decided and why.

Your question: **Fernhollow's management asks for a second region. Do we build it?**

1. These are the facts:

   | | |
   |---|---|
   | What one region can promise | At most 99.75%: about 108 minutes down in a month |
   | What two regions can promise | At most 99.989%: about 5 minutes down in a month |
   | When it is down | Technicians open the manuals as PDF. That is slower, but it works |
   | Cost of one region for real use | About 200 USD a month |
   | Cost of a second one | About the same again, plus a service that sends people to the region that works |
   | Rebuild in another region | About 30 minutes. That is an estimate, nobody has tried it |

2. You have at least three options: do nothing, write down the rebuild and practise it, or build the second region.
3. Write your decision in this form, one page at most:

   ```markdown
   # One short sentence with the decision
   - Date, and who decided
   ## Context      What forces us to decide? Facts, not opinions.
   ## Options      The three from above, or more.
   ## Decision     One paragraph.
   ## Consequences What gets better, what gets worse, when we look again.
   ```

4. Then compare it with this one. For a longer real example, read [the first decision of this kit](../../docs/architecture/adr/0001-container-apps-for-the-api.md).

<details>
<summary>One possible decision</summary>

**We stay in one region and practise the rebuild twice a year.**

- **Context:** technicians can work without the assistant for some hours, because they have the PDF manuals. One region promises at most 99.75%. Nobody has tried the rebuild yet.
- **Options:** do nothing; practise the rebuild; pay for a second region.
- **Decision:** we practise the rebuild. A second region costs about 200 USD a month more, and nobody needs the assistant every minute.
- **Consequences:** a failed region can stop the assistant for an hour or longer. That is what we give up. We look again when a safety rule depends on the assistant, or when the first practice takes longer than one hour.

You decided for the second region? That can be right too. Your page must say why the PDF manuals are not enough.

</details>

**Check it worked:** your page names one thing that you give up, and a date or an event when you look again.

## Check yourself

1. One service promises 99.9%. Is that your promise to the users?
2. A review found forty problems. What is still missing?
3. Your decision has only advantages. What is wrong?

<details>
<summary>Answers</summary>

1. No. Your app needs several services at once, and your own mistakes come on top.
2. The decisions: fix, later or accept, each with a name.
3. You left out an option, or you did not look long enough.

</details>

## Common mistakes

- **A plan for a disaster that nobody has ever tried.**
- **A second region for an app that can wait until tomorrow.** Ask first how people work without it.
- **Choosing the larger tool without a reason that you can name.** Somebody must run it.

## Clean up

Nothing to clean up. Everything ran on your computer.

## Next

- **Go on:** [module 16](../16-bridge-to-low-code/README.md) connects your service to an agent that somebody else builds without code.
- **For your second visit:** the [architect page](architect-depth.md), about promises, zones, regions, and where to run code. It also has an optional task, 15.5.
- **For a whole organisation:** the [platform page](enterprise-platform.md).
- **More to build:** the [challenges](CHALLENGES.md) of this module.
