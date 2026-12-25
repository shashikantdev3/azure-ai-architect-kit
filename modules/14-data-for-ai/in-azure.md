# Module 14, second part: a database in Azure

Optional. Do the tasks on your computer first: [module 14](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

The lab is free if you do not use the free tier of Cosmos DB yet. Otherwise it costs about 0.77 USD a day.

## The task

### Task 14.4: What does a read cost?

**Cost:** Free tier | **Time:** 40 min

Azure Cosmos DB has one currency for all work, the **request unit** (RU). Reading one small record by its ID costs about 1 RU.

The free tier covers one account per subscription and is chosen when the account is created. If you already use it, run `azd env set COSMOS_FREE_TIER false` in step 1; the lab then costs about 0.77 USD a day.

1. Create the database. It is its own project and never touches your main environment:

   ```bash
   cd labs/cosmos
   azd env new fh-cosmos
   azd provision
   azd env get-value COSMOS_ENDPOINT
   cd ../..
   ```

2. Load the turbines and read them in three ways:

   ```bash
   python labs/cosmos/turbines.py <COSMOS_ENDPOINT>
   ```

3. Compare the last three lines. Which way of reading would you design for?
4. Open `labs/cosmos/infra/lab.bicep`. Find the partition key, the switch that turns keys off, and the role that lets **you** read data.
5. Remove everything: `cd labs/cosmos`, `azd down --force --purge`, then `cd ../..`.

**Check it worked:** the read by site and ID should be the cheapest one. If you get error 403, wait two minutes: the role is new. Being Owner of the subscription is not enough, because Cosmos DB has its own data roles.

## Clean up

`azd down --force --purge` in `labs/cosmos`.

Did you use `scripts/sync_documents.py` with a real index? Then keep the folder `.sync` as long as the index exists. Without this list, the script does not know which old documents are in the index, and it cannot delete them.
