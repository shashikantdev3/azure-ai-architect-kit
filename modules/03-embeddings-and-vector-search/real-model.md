# Module 03, second part: a real embedding model

Optional. Do the tasks on your computer first: [module 03](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Both tasks cost nothing.

## The tasks

### Task 03.6: Look at the search in Azure

**Cost:** Free tier | **Time:** 30 min

You need the kit in Azure with the profile `free` or `payg` ([module 00](../00-setup-and-cost-safety/README.md)). `payg` costs money while it runs.

1. In the Azure portal open your search service, then **Search explorer**. Choose the index `fernhollow-docs` and the JSON view.
2. Run this, and note `@search.score` of the first results:

   ```json
   {"search": "rotor lock", "count": true, "select": "doc_id,section"}
   ```

3. Ask again, but only in one document:

   ```json
   {"search": "rotor lock", "count": true, "select": "doc_id,section", "filter": "doc_id eq 'lockout-tagout'"}
   ```

4. Open **Usage** on the overview page and find the size of the vectors.

**Check it worked:** the filter left only one document. The scores are far above 1, so they are not cosine values: this was a keyword search.

### Task 03.7: Meaning on your own computer

**Cost:** Local | **Time:** 30 min

1. Start Docker Desktop, then type `docker compose up -d`. The first start downloads about 3 GB, and you need about 8 GB of free memory.
2. Run the three commands of tasks 03.1, 03.3 and 03.4 again, each with `--mode local` at the end.
3. Compare the first two sentences in the table of task 03.1, and the question about the machine head.

**Check it worked:** you have a table with the stub and the real model next to each other. We expect that the two sentences move closer together. If they do not, please tell us.

## Clean up

`docker compose down` if you used Docker. `azd down --force --purge` if you used Azure.
