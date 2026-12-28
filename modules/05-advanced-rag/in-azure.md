# Module 05, second part: the semantic ranker in Azure

Optional. Do the tasks on your computer first: [module 05](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

The first 1,000 of these searches in a month are free.

The **semantic ranker** is a second librarian. The first one brings the best 50 results. The second one reads them and puts them into a better order.

## The task

### Task 05.5: Does a second look help?

**Cost:** Free tier + Pay-as-you-go | **Time:** 40 min

You need the kit in Azure with the profile `free` or `payg` ([module 00](../00-setup-and-cost-safety/README.md)). Microsoft's pages disagree on whether the semantic ranker works in the Free tier. You can find out.

1. In the Azure portal open your search service, then **Indexes**, `fernhollow-docs`, **Semantic configurations**. Add one: title field `title`, content field `text`, keyword field `section`.
2. Open **Search explorer** and choose the JSON view. Search without the ranker:

   ```json
   {"search": "what stops the rotor turning while I work inside", "select": "doc_id,section", "top": 5}
   ```

3. Search again with it. Put the name of your configuration in:

   ```json
   {"search": "what stops the rotor turning while I work inside", "select": "doc_id,section", "top": 5, "queryType": "semantic", "semanticConfiguration": "YOUR-NAME"}
   ```

4. Compare the order, and look at `@search.rerankerScore`: 4 means a complete answer, 0 means nothing useful. Do the same with a fault code and with one question of your own.
5. An error in the Free tier? Write the message down.

**Check it worked:** you have the order before and after for three questions, and one sentence, "works in the Free tier" or "does not work", with the date. We would like to have it: open a pull request for the [verification log](../../docs/maintainers/verification-log.md).

## Clean up

`azd down --force --purge`.
