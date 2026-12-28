# Module 10, architect depth: Observability and tracing

For your second visit, after the tasks in [module 10](README.md). You need this page when you design such a system for real users, or before an interview. Bigger tasks to build on your own are in the [challenges](CHALLENGES.md).

**In the code:** `src/fernhollow/telemetry.py` and `scripts/show_trace.py`. The app starts telemetry first, in `src/api/app/__init__.py`. If the web framework loads before it, the incoming requests are not recorded, and no error tells you so.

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

## More mistakes to avoid

- **Loading the web framework before telemetry.** Requests are missing and nothing warns you.
- **`count()` on sampled data.** The numbers are too low exactly when traffic is high.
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

## Exam skills

AI-103 (monitor and trace AI solutions), AZ-305 (design a monitoring solution).
