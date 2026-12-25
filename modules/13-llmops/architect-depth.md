# Module 13, architect depth: LLMOps, from change to release

For your second visit, after the tasks in [module 13](README.md). You need this page when you design such a system for real users, or before an interview.

**What can change, and what to do about it.**

| Part | Who changes it | How you keep control |
|---|---|---|
| Code | Developer | Pull request and tests |
| Prompt | Anybody with an opinion | It lives in the repository and is reviewed like code |
| Model | You, or Azure at an upgrade or retirement | Choose the upgrade setting on purpose; retirement dates go into a calendar |
| Documents | The business, every day | Reviewed source, incremental update (module 14), a daily evaluation |
| Settings (scores, number of chunks) | Developer | In code, not in the portal |
| Golden set | You | Change it in its own pull request, never together with the app |

**Model upgrades.** Each deployment has `versionUpgradeOption`. This kit uses `OnceNewDefaultVersionAvailable`: Azure moves you when a new default version arrives. It is fine for learning. In production many teams choose `OnceCurrentVersionExpired`, test the new version themselves, and move before the old one ends. `NoAutoUpgrade` sounds safest and is not: the deployment **stops working** on the retirement day ([model versions](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/model-versions), page dated 2026-12-16).

**Sign-in without a password.** The pipeline uses **OpenID Connect** (OIDC). GitHub gives the job a short-lived, signed note: "this is repository X, environment Y". Azure checks it against a **federated credential** that you created. Three details cause most failures:

- The name must match exactly.
- Repositories created after 15 July 2026 also carry numeric IDs in that name. Older guides do not show it.
- When the job uses an environment, the branch name is no longer part of it. Then the environment's own rules must say which branches may deploy.

Never give these rights to pull requests from forks. Anyone can open one.

**The gate has two speeds.** On every pull request: free checks that always give the same result, such as tests, the stub evaluation and a Bicep build. Before a release: the slow, paid checks with the real model, attack tests and a judge. A real model does not give the same score twice. Repeat the run, look at the spread, and set the tolerance above it. Otherwise people learn to press "run again".

**Foundry has gates too.** The azd extension `azure.ai.evaluations` can run a cloud evaluation and fail the job below a pass rate. It was still in beta on 2026-12-25 ([extension](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)).

**Agents and "latest".** When you save an agent in Foundry, a new version exists, and by default the endpoint uses the latest one at once. Pin the version for production ([configure an agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-agent), page dated 2026-12-16).

**Rollout.** Container Apps can keep several **revisions** and split the traffic. **Blue-green** means that the new version runs next to the old one with no users, you test it, then switch. **Canary** means that 10% of the users get it first. Two traps. This kit's `azd deploy` replaces the old version at once, so it can do neither. And when the app goes back, the index does not: build a new index next to the old one, and switch by name.

**Infrastructure as code.** All of Azure in this kit comes from Bicep. Always look at the preview first (`azd provision --preview`, or "what-if"). A clean preview is not a promise: quota, policy and names can still stop the deployment. **Azure Verified Modules** are ready-made Bicep modules maintained by Microsoft. They save work and are still version 0.x, so pin the exact version.

**The same in Azure DevOps.** The ideas are the same and two names differ. The sign-in without a password is a "service connection with workload identity federation". The approval belongs to an "environment", under "approvals and checks".

**Not deployed by this kit:** traffic splitting between revisions, signed images, deployment stacks (Azure protects or removes a set of resources as one unit), and a gate with a real model on pull requests (challenge C13.1).

## Practise

### Task 13.5: Look before you change Azure

**Cost:** Pay-as-you-go | **Time:** 30 min

You need the kit in Azure ([module 00](../00-setup-and-cost-safety/README.md)). Nobody has run these steps yet.

1. Change something small in the setup, for example `azd env set AZURE_AI_CHAT_CAPACITY 20`.
2. See what would happen, without doing it: `azd provision --preview`.
3. Set the value back to 30.
4. In your own fork, you can also run the pipeline from task 13.4. Follow [the setup guide](../../docs/maintainers/deploy-test-setup.md).

**Check it worked:** the preview names the model deployment and nothing else.

## Interview questions

1. The answers got worse, but nobody deployed anything. What happened?
2. What is different between DevOps and LLMOps?
3. How does your pipeline sign in to Azure, and why like that?
4. A new model version is available. Take me through the upgrade.

<details>
<summary>Model answers</summary>

1. Something outside the code changed. I compare the release record of a good day with today: model version, documents, settings, index. A common cause is an automatic model upgrade or a document that somebody replaced. If all is equal, I check whether users ask new kinds of questions, and add those to the golden set. Then I decide between going back and repairing.
2. The base is the same: version control, tests, automation, small steps. Three things are added. More parts can change behaviour, such as prompt, model and documents. Tests give a score and not only pass or fail, so I need limits and tolerance. And the app can become worse without a release, so evaluation continues in production.
3. With OIDC and a federated credential. No password is stored, so none can leak or expire on a holiday. Azure trusts exactly one repository and one environment, and that environment needs an approval and accepts only the main branch. The identity has rights on one subscription or resource group.
4. I read the release notes and the retirement date of the old version. I create a second deployment, run the golden set, the attack tests and the cost comparison against both, several times. If the result is equal or better, I send 10% of the traffic to it, watch errors, speed and the daily quality sample, then increase. The old deployment stays until I am sure. The record shows the new version.

</details>

## Exam skills

AI-103 (operationalise AI solutions), AZ-400 (pipelines and infrastructure as code), AZ-305 (deployment design).
