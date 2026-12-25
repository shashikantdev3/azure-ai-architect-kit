# Module 12, second part: a real gateway in Azure

Optional. Do the tasks on your computer first: [module 12](README.md).

**Nobody has run these steps yet.** They are written from Microsoft's documentation. If something does not work, [tell us](https://github.com/shashikantdev3/azure-ai-architect-kit/issues).

The lab costs less than 1 USD if you remove it within two hours, and about 5 USD a day if you forget it.

In Azure, the gateway is a service called **Azure API Management**, often shortened to APIM. It can stand in front of any API.

## The task

### Task 12.4: A real gateway

**Cost:** Pay-as-you-go | **Time:** 75 min

The lab creates its own resource group with one model, one gateway (tier Basic v2, 0.21 USD an hour) and two teams. The limit is very low on purpose.

1. Create it. This usually takes some minutes.

   ```bash
   cd labs/gateway
   azd auth login
   azd env new fh-gateway
   azd provision
   ```

2. In the Azure portal open the resource group `rg-fh-gateway`, then the API Management service, then **Subscriptions**. **Show/hide keys** shows the primary keys of `team-a` and `team-b`.
3. Open **two** terminals in `labs/gateway`. Put the key of `team-a` into the first and the key of `team-b` into the second. Do not save them in a file. PowerShell first, bash second:

   ```powershell
   $env:GATEWAY_KEY = Read-Host "Key"
   ```

   ```bash
   read -rs GATEWAY_KEY && export GATEWAY_KEY
   ```

4. In the first terminal, ask until the gateway says no. `azd env get-values` shows `GATEWAY_URL`.

   ```bash
   python ask.py <GATEWAY_URL>
   ```

5. At once, run the same command in the second terminal. The limit counts per minute, so be quick. Team B still gets answers: each team has its own counter.
6. Read `infra/policy.xml`. Three steps do the whole job: limit, remove the key, sign in.
7. Tear down: `azd down --force --purge`, then `cd ../..`. Without `--purge` the name of the gateway stays reserved for 48 hours.

**Check it worked:** team A gets `200` a few times and then `429` with a waiting time, while team B still gets `200`. If the very first call returns 401 or 403 from the model, wait ten minutes for the role and try again. If it stays 401, run `azd env set GATEWAY_TOKEN_AUDIENCE https://ai.azure.com` and `azd provision`. Microsoft's pages name both values, and this kit has not yet proven which one the gateway needs.

## Clean up

`azd down --force --purge` in `labs/gateway`. Look into the portal: the resource group `rg-fh-gateway` must be gone. Close the terminals that hold the keys.
