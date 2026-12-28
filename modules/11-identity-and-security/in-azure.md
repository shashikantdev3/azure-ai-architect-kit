# Module 11, second part: a private door in Azure

Optional. Do the tasks on your computer first: [module 11](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

Task 11.3 costs less than 1 USD. Task 11.4 costs about 4 USD a day.

## The tasks

### Task 11.3: Lab: a door without a street

**Cost:** Pay-as-you-go | **Time:** 60 min

This is the best way to remember this module. The lab is its own project with its own resource group. It creates a storage account with the public door closed, a private endpoint, and a small container that runs for a few seconds inside the network and writes down what it sees.

1. Provision it. `eastus` or `swedencentral` both work.

   ```bash
   cd labs/private-network
   azd auth login
   azd env new fh-net
   azd provision
   ```

2. Knock from outside. Use the host name printed as `STORAGE_HOST` by `azd env get-values`:

   ```bash
   python probe.py <STORAGE_HOST>
   ```

   You see a **PUBLIC** address, and the service refuses you.
3. Knock from inside. In the Azure portal open the resource group `rg-fh-net`, then `probe-without-dns`, **Containers**, **Logs**. It *also* sees a **PUBLIC** address, although the private endpoint exists. Why?
4. Link the phone book to the network, and look at the new container `probe-with-dns`:

   ```bash
   azd env set LINK_DNS true
   azd provision
   ```

5. Tear down: `azd down --force --purge`, then `cd ../..`.

**Check it worked:** the second probe prints a **PRIVATE** address that starts with `10.50.2.`, while your laptop still gets the public one. The last line of the output (`answer:`) may show an error code in every case, because the probe does not sign in. The network let it through; the badge check did not.

### Task 11.4: Deploy the secure profile

**Cost:** Secure | **Time:** 60 min

Costs about 4 USD for a full day, so finish on the same day.

1. Run `azd env new fh-secure`, `azd env set DEPLOYMENT_PROFILE secure`, `azd up`.
2. Open the app and ask a question. It must answer with a source.
3. Now try from your laptop: `python scripts/run_eval.py --profile payg`. It uses the same services with **your** badge, and you have the right roles. In `payg` it works. Here it must fail, because your laptop is outside the network. Read the message: it should name the network and not your sign-in. (This kit has not proven the exact text yet.)
4. In the portal open the network security group `nsg-private-endpoints-...` and read its rules from the lowest number up.
5. `azd down --force --purge`.

**Check it worked:** the app answers, and your laptop is refused although you have the right roles.

## Clean up

`azd down --force --purge` in `labs/private-network`, and for task 11.4 in the main folder. Look into Cost Management the next day: nothing should be left.
