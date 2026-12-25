# Module 01, second part: real models

Optional. Do the tasks on your computer first: [module 01](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Task 01.5 costs less than 0.50 USD in Azure. The other two cost nothing.

## The tasks

### Task 01.5: Two models in Azure, with numbers

**Cost:** Pay-as-you-go | **Time:** 60 min

You need the kit in Azure with the profile `payg` ([module 00](../00-setup-and-cost-safety/README.md)).

1. Open the [Foundry portal](https://ai.azure.com). **Microsoft Foundry** is the place where Azure keeps its AI models. Choose the resource `ai-...` and its project `fernhollow`, then the list of deployments.
2. Find `chat`. Note its model, its version, its type and its limit in tokens per minute (**TPM**). They come from `infra/modules/foundry.bicep`.
3. Add a second deployment: model gpt-5.4-nano, name `chat-nano`, type Global Standard, limit 10,000 TPM.
4. Give both the test. In PowerShell:

   ```powershell
   python scripts/run_eval.py --profile payg --label mini
   $env:AZURE_AI_CHAT_DEPLOYMENT = "chat-nano"
   python scripts/run_eval.py --profile payg --label nano
   Remove-Item Env:AZURE_AI_CHAT_DEPLOYMENT
   ```

   In bash, put the variable in front of the second command: `AZURE_AI_CHAT_DEPLOYMENT=chat-nano python scripts/run_eval.py ...`.
5. Compare the two new files. Put your own file names in:

   ```bash
   python modules/01-foundry-and-models/starter/compare_results.py eval/results/payg-DATE-mini.json:gpt-5.4-mini eval/results/payg-DATE-nano.json:gpt-5.4-nano
   ```

6. Read three questions where the two models give different answers.
7. Tear down: `azd down --force --purge`. This also removes `chat-nano`.

**Check it worked:** you have one line for each model, and one sentence that says which one you take and why. `hit` is the same for both, because the search is the same.

### Task 01.6: When does the model go away?

**Cost:** Local | **Time:** 15 min

No account needed: both pages are public.

1. Open the [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Find gpt-5.4-mini and text-embedding-3-small.
2. Open the [quotas page](https://learn.microsoft.com/azure/foundry/openai/quotas-limits) and see how the limits grow from tier to tier.
3. What in Fernhollow must be tested again when the chat model changes? And when the embedding model changes?

**Check it worked:** you have both dates, and a reminder in your calendar six months before the earlier one. A new embedding model is the harder case: the whole search index must be built again (module 03).

### Task 01.7: A model on your own computer

**Cost:** Local | **Time:** 45 min

1. Start Docker Desktop, then type `docker compose up -d`. The first start downloads about 3 GB, and you need about 8 GB of free memory.
2. Run `python scripts/run_eval.py --profile local --label llama`. The small model is slow; this can take a long time.
3. Compare the file with the one from task 01.1.

**Check it worked:** the tokens are no longer 0. `hit_rate` can differ too, because this setup also uses another model for the search. Never use these numbers to predict a model in Azure.

## Clean up

`azd down --force --purge` if you used Azure. `docker compose down` if you used Docker.
