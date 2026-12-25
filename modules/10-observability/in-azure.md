# Module 10, second part: the same questions in Azure

Optional. Do the tasks on your computer first: [module 10](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Costs a few cents.

```mermaid
flowchart LR
    api[the app] -->|OpenTelemetry| ai[Application Insights]
    ai --> la[(Log Analytics)]
    la --> kql[questions in KQL, alerts]
```

**OpenTelemetry** is the open standard for this data. **Application Insights** receives it and draws it. **Log Analytics** stores it as tables that you query with **KQL**, a query language that reads from top to bottom. The kit sets a daily limit of 1 GB (no limit in the `full` profile).

## The task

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
