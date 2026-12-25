# Module 10: Observability and tracing

**You will build:** a trace that shows every step inside one question with its time, and an error budget that tells you when to stop releasing.
**Time:** about 4 hours. **Cost:** Local for most tasks; one optional Pay-as-you-go task (a few cents). **Week:** 9.
**You know it worked when:** `python scripts/show_trace.py` prints four lines for one question, you have solved the three puzzles by reading traces only, and your error budget passes 14 tests.
**Short on time?** Do tasks 10.1 and 10.2 (45 minutes).
**Certifications:** AI-103 (monitor and trace AI solutions), AZ-305 (design a monitoring solution).
**Unknown word?** Look in the [glossary](../../docs/glossary.md).

## The idea in plain English

You order a parcel and it arrives three days late. "It was late" does not help you. The tracking page does: packed in one hour, two days in the sorting centre, one hour in the van. Now you know whom to call.

A **trace** is the tracking page of one question. Each step is a **span**: a name, a start, an end, and a few facts. With a trace you can answer "why was this answer slow, wrong or empty?" without guessing.

Two other kinds of telemetry work next to it. A **metric** is a number over time, such as requests per minute; you put alerts on metrics. A **log** is a line of text written by the code. Start with a metric to see *that* something is wrong, open a trace to see *where*, and read the logs to see *why*.

## What changes in Fernhollow Assist

New: `src/fernhollow/telemetry.py` and `scripts/show_trace.py`. The app also gets a fix. It used to switch telemetry on after the web framework was loaded. In that order the incoming requests are not recorded, and no error tells you so. It now happens first, in `src/api/app/__init__.py`.

```mermaid
flowchart LR
    q([question]) --> api[API<br/>one request]
    api --> e[embed question]
    api --> s[search index]
    api --> w[write answer]
    api -.->|OpenTelemetry| ai[Application Insights]
    ai --> la[(Log Analytics<br/>AppRequests, AppDependencies)]
    la --> kql[KQL query, alert, workbook]
```

**OpenTelemetry** is the open standard for this data. **Application Insights** receives it and draws it. **Log Analytics** stores it as tables that you query with **KQL**, a query language that reads from top to bottom. The kit deploys both services, with a daily limit of 1 GB (no limit in the `full` profile).

## Tasks

### Task 10.1: See inside one question

**Cost:** Local | **Time:** 15 min

1. Run this. If it says that OpenTelemetry is missing, install the packages again: `pip install --only-binary :all: -r requirements-dev.txt`.

   ```bash
   python scripts/show_trace.py "What is the wind speed limit for climbing the tower?"
   ```

2. Read the tree. The first line is the whole question; the lines below it are the steps.
3. Ask something the documents do not cover: `"Give me a pizza recipe"`. Which step is missing now, and why does that save money?
4. Now ask `"Who won the football match?"`. The documents do not cover this either. Why is the step back?

<details>
<summary>Answers</summary>

The search always brings its four best pieces of text (`hits=4`). For the pizza, all four are below the minimum score, so the app throws them away. It answers "I don't know" without calling the model, so you pay for no answer. For the football match, a few pieces share words with the question and pass. The app sends them to the model, and the model has to say "I don't know". The user reads the same sentence, but the second one cost money.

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

1. `search index` takes 1.5 seconds and everything else is fast. A bigger model would not help. Check the search service: tier, load, region.
2. `write answer` is missing although the search found four hits. The app threw all of them away, so the minimum score is too high. Users see "I don't know".
3. The same two steps repeat six times. The answer is right, so users do not complain, but you pay for six searches and wait for them. Look for a loop or a retry in the code.

</details>

**Check it worked:** you found all three without opening a source file.

### Task 10.3: From records to a decision

**Cost:** Local | **Time:** 60 min

A **service level objective** (SLO) is a promise you make to yourself, such as "99% of questions get an answer". The **error budget** is the other 1%: the failures you may have. When it is used up, you stop releasing features and repair.

1. Open `modules/10-observability/starter/slo_starter.py` and write its four functions.
2. Run `pytest modules/10-observability/starter` until it passes. The reference answer is `solution.py`.

**Check it worked:** all 14 tests pass, and you can say why a question stopped by the safety filter is not a failure of the app.

### Task 10.4: Ask Azure the same questions

**Cost:** Pay-as-you-go | **Time:** 45 min

1. After `azd up`, ask the app five questions. Wait about five minutes; telemetry is not instant.
2. In the Azure portal open your Application Insights resource, then **Investigate** > **Transaction search**. Open one `/api/chat` request. You see the calls to the model and to AI Search below it, as in Task 10.1.
3. Open the **Log Analytics workspace** (`log-...`), then **Logs**, and run this:

   ```kusto
   AppRequests
   | where TimeGenerated > ago(1h) and Name has "/api/chat"
   | summarize requests = sum(ItemCount),
               failed   = sumif(ItemCount, Success == false),
               p95_ms   = percentile(DurationMs, 95)
     by bin(TimeGenerated, 5m)
   ```

4. Which call takes the most time?

   ```kusto
   AppDependencies
   | where TimeGenerated > ago(1h)
   | summarize calls = sum(ItemCount), p95_ms = percentile(DurationMs, 95) by Target
   | order by p95_ms desc
   ```

5. What fills the store? This table counts in MB.

   ```kusto
   Usage
   | where TimeGenerated > ago(1d) and IsBillable
   | summarize MB = sum(Quantity) by DataType
   | order by MB desc
   ```

6. Tear down: `azd down --force --purge`.

**Check it worked:** query 3 shows your five requests, and query 4 names your model host and your search host. No Azure? Tasks 10.1 to 10.3 teach the same reading skill.

### Task 10.5: Explain it in 60 seconds

**Cost:** Local | **Time:** 15 min

Explain to a study partner: metric, trace and log with one example each, what an error budget decides, and why you do not store every question.

**Check it worked:** all points in about a minute, without notes.

## Architect depth

Optional on a first read.

**Count records correctly.** By default the Azure Monitor package keeps about five traces per second and drops the rest. This is **sampling**, and it keeps the bill small. Each stored row says in `ItemCount` how many requests it stands for, so use `sum(ItemCount)` and never `count()` ([sampling](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-sampling), page dated 2026-10-09). Metrics are not sampled, so put availability and latency alerts on metrics. The other side of sampling: one bad answer among thousands may have no trace.

**What to promise.** Microsoft's Well-Architected guidance gives no number for AI apps. Choose your own, for each user journey:

| Measure | Example target | Note |
|---|---|---|
| Answered without an error | 99% in 30 days | A safety block or "I don't know" is not an error |
| Time to the full answer, p95 | under 8 s | Never use the average; it hides the slow ones |
| Too many requests (429) | under 0.5% | Tells you about model quota before users do |
| Grounded answers, from a daily sample | above 95% | Uses the judge from module 09 |
| Cost per answer | under 0.01 USD | Catches loops and prompts that grow |

The targets are examples, not standards. For scale: 99.9% allows 43 minutes of failure in a month.

**AI telemetry has its own names, and they still change.** OpenTelemetry has conventions for model calls, tools and agents: span names such as `chat gpt-5.4-mini` and `execute_tool get_turbine`, and attributes such as `gen_ai.usage.input_tokens`. They moved to [their own repository](https://github.com/open-telemetry/semantic-conventions-genai) in November 2026 and are still marked "Development". The metric names changed in that move. Check what your packages really send before you build a dashboard on it. One trap when you count tokens: the span of an agent already contains the tokens of its model calls. If you add up all spans, you count them twice.

**Which package.** This kit uses `azure-monitor-opentelemetry`. Microsoft points new apps to `microsoft-opentelemetry`, which also understands several agent frameworks. Existing apps do not have to move ([enable OpenTelemetry](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-enable), page dated 2026-10-09).

**Questions are personal data.** "My badge number is 4711 and I hurt my back" is a normal thing to type into a chat. The default is right: model messages are not recorded. `trace_service` puts counts and names on spans, never text. If you need the text to evaluate quality, decide it on purpose: take a small sample, set a short retention, restrict who can read it, and tell the users. A log line such as `log.info(question)` goes around every one of these controls.

**Money.** Log Analytics costs 2.30 USD per GB in East US after the first 5 GB a month. Text is what fills it. The daily cap in this kit protects a learner. In production a cap is a last resort, because after it is reached you are blind for the rest of the day ([table plans and costs](https://learn.microsoft.com/azure/azure-monitor/logs/data-platform-logs), page dated 2026-09-21).

**Alerts people do not ignore.** Alert on what users feel (failures, slow answers, budget used too fast), not on CPU. Every alert needs an owner and a first step to take. A metric alert is cheaper and faster than a log alert that runs every minute.

**Foundry has tracing too.** For agents that run in Foundry, the portal shows traces from a connected Application Insights resource. It is generally available for prompt, hosted and external agents ([agent tracing](https://learn.microsoft.com/azure/foundry/observability/concepts/trace-agent-concept), page dated 2026-11-24).

**Not deployed by this kit:** **Azure Managed Grafana** (dashboards that combine Azure with other sources, about 25 USD a month plus users), **Azure Monitor dashboards with Grafana** (free, for Azure data), **Microsoft Sentinel** (finds attacks in logs; the security team's tool), and **Network Watcher** flow logs.

## Common mistakes

- **Loading the web framework before telemetry.** Requests are missing and nothing warns you.
- **`count()` on sampled data.** The numbers are too low exactly when traffic is high.
- **An average for latency.** Nine fast answers hide one that took 30 seconds.
- **Counting "I don't know" as an outage.** It is a quality signal; track it separately.
- **A dashboard with 40 charts.** Nobody looks at it. Start with the five measures above.
- **The user's name as a metric label.** Azure then stores a separate line of numbers for every user. That is slow, costly and a privacy problem.

## Interview questions

1. Users say the assistant is slow. What do you do first?
2. How do you define an SLO for an AI assistant?
3. Would you log prompts and answers in production?
4. The monitoring bill is higher than the model bill. What now?

<details>
<summary>Model answers</summary>

1. I check the p95 over time: is it slow for everyone, and since when? Then I open a few slow traces and look for the longest step. Slow search points to tier, load or region. A slow model call points to a long answer, a long prompt, or 429 errors with retries. Many repeated steps point to a loop. Only then do I change something, and I measure again.
2. For each user journey, not for the server. For "a technician asks a question" I choose the share answered without an error and the p95 time, and I add a quality target from a daily sample, because a fast wrong answer is also a failure. Safety blocks and honest "I don't know" answers are counted separately. The error budget decides between features and repairs.
3. Not by default. I store counts, times, model, versions and document ids. That solves most incidents. If quality work needs text, I sample a small part with a legal basis, remove personal data where possible, keep it for a short time in a table with separate access, and tell users.
4. I look at which tables and which code fill it. Usually it is debug logs or full prompts. I stop writing those, lower the log level, sample traces, and move log tables that are rarely read to a cheaper plan. I do not use the daily cap as the solution, because it removes the evidence on the busiest day.

</details>

## Clean up

Nothing local stays behind. If you did Task 10.4: `azd down --force --purge`.

## Next

Pick a [challenge](CHALLENGES.md). In module 11 (coming next) you decide who may talk to what, and over which network.
