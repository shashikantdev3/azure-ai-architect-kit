# Module 04, second part: the index in Azure

Optional. Do the tasks on your computer first: [module 04](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Task 04.4 is free with the profile `free`. Task 04.5 costs about 0.25 USD for the questions, and the services cost money while they run ([costs](../../docs/costs.md)).

## The tasks

### Task 04.4: Look into the index

**Cost:** Free tier | **Time:** 20 min

You need the kit in Azure with the profile `free` or `payg` ([module 00](../00-setup-and-cost-safety/README.md)).

1. In the Azure portal open your search service, then **Indexes**, then `fernhollow-docs`.
2. Look at the fields. Compare them with `index_definition` in `src/fernhollow/retrieval.py`.
3. Open **Search explorer** and type `Y-310`. Which pieces come back?

**Check it worked:** the index has 47 documents. Azure calls each piece a document. The field `text_vector` has 1,536 dimensions with `payg`, and 768 with `free`.

### Task 04.5: Three kinds of search, measured

**Cost:** Pay-as-you-go | **Time:** 30 min

You need the profile `payg`.

1. Run the 37 questions three times. Only the kind of search changes. In PowerShell:

   ```powershell
   $env:SEARCH_MODE = "vector";  python scripts/run_eval.py --profile payg --label vector
   $env:SEARCH_MODE = "keyword"; python scripts/run_eval.py --profile payg --label keyword
   $env:SEARCH_MODE = "hybrid";  python scripts/run_eval.py --profile payg --label hybrid
   Remove-Item Env:SEARCH_MODE
   ```

   In bash, put the variable in front: `SEARCH_MODE=vector python scripts/run_eval.py ...`.
2. Put `hit_rate` and `mrr` of the three runs into a small table.
3. Find one question that keyword search wins, and one that vector search wins.
4. Tear down: `azd down --force --purge`.

**Check it worked:** you have the table and two examples. Compare it with [task 03.4](../03-embeddings-and-vector-search/README.md#task-034-all-questions-at-once), where the vectors came from a stand-in.

## Clean up

`azd down --force --purge`.
