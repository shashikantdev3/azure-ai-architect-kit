# Module 07, second part: a real model

Optional. Do the tasks on your computer first: [module 07](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Costs nothing on your own computer. In Azure it is less than 0.10 USD.

## The task

### Task 07.4: One agent or three?

**Cost:** Local + Pay-as-you-go | **Time:** 45 min

Several agents are only worth it if the result is better. Measure it. You need a real model: Azure after `azd up` (`--profile payg`), or your own computer after `docker compose up -d` (`--profile local`).

1. Run the visit with a real model: `python scripts/run_visit.py plan T-07 --by ana --profile payg`. The history shows the number of model calls.
2. Give the same job to the single agent from module 06: `python scripts/run_agent.py --profile payg "Plan a maintenance visit for T-07: diagnosis, parts with price and stock, safety rules."`
3. Compare both for T-07 and T-21: facts that are right, facts that are missing, number of model calls, seconds. Both scripts print the last two.

**Check it worked:** you have a small table and a decision: one agent or three for this job, and why.

## Clean up

Delete `.visits.db`. If you used Azure: `azd down --force --purge`. If you used Docker: `docker compose down`.
