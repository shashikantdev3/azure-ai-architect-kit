# Module 09, second part: a real model and a real shield

Optional. Do the tasks on your computer first: [module 09](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Costs less than 0.50 USD in Azure.

## The task

### Task 09.4: Measure a real model and a real shield

**Cost:** Local + Pay-as-you-go | **Time:** 60 min

1. After `azd up`, run the judge with a real model and compare kappa with Task 09.1:

   ```bash
   python scripts/run_quality.py judge --profile payg
   ```

2. Run the attacks without and with **Prompt Shields**, the shield of Azure AI Content Safety. Your Foundry resource already includes it, and your sign-in from `azd auth login` has the right role.

   ```bash
   python scripts/run_quality.py attacks --profile payg
   python scripts/run_quality.py attacks --profile payg --shield azure
   ```

3. Write one line per category: before, after, and your decision.

**Check it worked:** you have a small table with real numbers. No Azure? Use `--profile local` for the judge and `--shield rules` for the attacks.

## Clean up

`azd down --force --purge`.
