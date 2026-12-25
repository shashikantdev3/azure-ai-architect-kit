# Module 12: AI gateway and cost control

- **You will build:** limits for each team in front of one shared model, and a bill for each team.
- **Time:** about 2 hours. Little time? Do tasks 12.1 and 12.3 (35 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

Fernhollow, our made-up wind power company, has one AI model, and three teams use it. One evening the report job sends 1,800 questions. The model can only do so much in a minute, so a technician at a turbine gets the answer "too busy". At the end of the month there is one bill, and nobody knows who caused it.

An **AI gateway** stands between the teams and the model. Every team calls the gateway, never the model. The gateway does three things:

- It gives each team a **limit**, and says no when the limit is reached.
- It **counts** what each team used. That is the bill.
- It keeps the **sign-in** for the model to itself. No team has a key to the model.

In Azure this is a job for **Azure API Management** (often shortened to APIM), a service that stands in front of any API.

## What changes in Fernhollow Assist

There is a small simulation of a gateway, `src/fernhollow/gateway.py`. The app itself stays as it is.

```mermaid
flowchart LR
    a[Maintenance app] -->|key of team A| g
    b[Office app] -->|key of team B| g
    c[Report job] -->|key of team C| g
    subgraph g[Gateway]
        l[limit per team] --> m[count tokens] --> s[own sign-in]
    end
    g --> f[one shared<br/>model deployment]
    m -.-> r[(tokens per team:<br/>the bill)]
```

## Tasks

### Task 12.1: Meet the noisy neighbour

**Cost:** Local | **Time:** 15 min

1. Three teams share one model. It can do 30,000 **tokens** a minute (a token is a piece of a word). Run half an hour without limits:

   ```bash
   python scripts/simulate_gateway.py
   ```

   ```text
   team          asked  answered  share  no: gateway  no: model     USD
   maintenance     150        36    24%            0        114    0.08
   office           60         6    10%            0         54    0.01
   report-job     1800       390    22%            0       1410    0.85
   ```

   Which team causes the trouble? Which teams suffer?
2. Now give each team its own limit: add `--limits` to the same command. In this example we decided: 12,000 tokens a minute for maintenance, 6,000 for the office and 12,000 for the report job. Together that is the 30,000 of the model.
3. The report job gets fewer answers than before. Is that a mistake? What would you tell its owner?

<details>
<summary>Compare</summary>

- The report job asks 1,800 questions and uses up the model for everybody.
- With limits, maintenance goes from 24% to 100% and office from 10% to 100%. The report job goes from 22% to 10%. Now the gateway says no, and the model is never too busy.
- It is not a mistake. Nobody waits for a report at a turbine. The job can run at night, or as a **batch**: the answers come within 24 hours and cost half.

</details>

**Check it worked:** you see 100% twice, and the column `no: model` is 0 for all teams.

### Task 12.2: Write the bill

**Cost:** Local | **Time:** 60 min

Open `modules/12-ai-gateway-and-cost/starter/cost_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. One call, one team.** Write `cost` and `bill`.

```bash
pytest modules/12-ai-gateway-and-cost/starter -x -k "question or cached or refused or bill"
```

**B. Yes or no.** Write `status`: the answer of the gateway, as a number. 200 means yes. 429 means "wait a moment". 403 means "waiting does not help this month".

```bash
pytest modules/12-ai-gateway-and-cost/starter -x -k "status"
```

**C. Pay by the hour?** Write `reserved_pays_off`. You can rent a fixed part of a model by the hour. Azure calls it **provisioned throughput**. When is that cheaper than paying for each token?

```bash
pytest modules/12-ai-gateway-and-cost/starter -x -k "reserved"
```

**Check it worked:** the three commands say `5 passed`, `5 passed` and `1 passed`.

### Task 12.3: Make it cheaper

**Cost:** Local | **Time:** 20 min

1. The same half hour, with two cheaper models:

   ```bash
   python scripts/simulate_gateway.py --limits --model gpt-5.4-nano
   python scripts/simulate_gateway.py --limits --model gpt-6-luna
   ```

   Look at the line `total`.
2. There are more ways to pay less:

   | What you change | The catch |
   |---|---|
   | A smaller model | The answers can get worse |
   | A shorter prompt: three pieces of the manual, not four | The right piece can be missing |
   | A limit on the length of the answer | Some answers are cut off |
   | Batch: half the price | The answer comes within 24 hours, not now |
   | Rent a part of a model by the hour (provisioned throughput) | At least about 10,950 USD a month for gpt-5.4-mini, used or not |

   In which order would you try them for Fernhollow?
3. What must happen before a smaller model goes live?

<details>
<summary>One possible order</summary>

1. The smaller model. It saves the most.
2. The limit on the length. It is one setting.
3. The shorter prompt.
4. Batch, but only for the report job. Never for a technician who waits.
5. Renting comes last. Fernhollow is far too small for it.

Before the smaller model goes live, run the test questions of [module 05](../05-advanced-rag/README.md) and the attacks of [module 09](../09-evaluation-and-safety/README.md) with both models, and compare.

</details>

**Check it worked:** the same work costs 0.83 USD with gpt-5.4-mini, 0.22 with gpt-5.4-nano and 0.11 with gpt-6-luna. Your order begins with something that you can measure.

## Check yourself

1. All teams use the same key for the model. What can you not do?
2. A budget in Azure is reached. Do the calls stop?
3. You have one app and one team. Do you need a gateway?

<details>
<summary>Answers</summary>

1. You cannot limit a single team, and you cannot write a bill.
2. No. A budget sends an email. The data for it arrives 8 to 24 hours late.
3. No. It costs money, and it is one more thing that can fail.

</details>

## Common mistakes

- **Renting a machine after the first "too busy".** Look first: is it one loud team?
- **A second model resource, to get twice the capacity.** For the usual kind of deployment, called Global Standard, the limit belongs to the whole subscription, the account that Azure sends the bill for.
- **Trying again in three places.** App, gateway and client each try three times, and one question becomes 27 calls.

## Clean up

Nothing to clean up.

## Next

- **Go on:** in [module 13](../13-llmops/README.md) a pipeline decides whether a change may go live.
- **With Azure or a real model:** [see a real gateway say no](in-azure.md), a lab for less than 1 USD, if you remove it on the same day. A forgotten gateway costs about 150 USD a month. Nobody has tried this lab yet.
- **For your second visit:** the [architect page](architect-depth.md), about prices, and what a gateway cannot do.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
