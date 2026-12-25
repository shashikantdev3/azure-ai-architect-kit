# Module 11: Identity and security

- **You will build:** three small checks that decide who gets in, and a list of the weak points of a real setup.
- **Time:** about 1.5 hours. Little time? Do task 11.2 (30 minutes, no code).
- **Cost:** nothing.
- **Before you start:** open a terminal in the kit's folder and type `.venv\Scripts\activate` ([how](../00-setup-and-cost-safety/README.md#task-002-come-back-tomorrow)). Unknown word? [Glossary](../../docs/glossary.md#security-cost-releases-and-data-modules-11-to-16).

## The idea in plain English

Think of an office building.

- At the reception you show a **badge**. It says who you are. That is **identity**. In Azure it is **Microsoft Entra ID** (called Azure Active Directory until 2023).
- Your badge opens some rooms and not others. That is **authorisation**: a **role** on a resource.
- Some rooms have no door to the street at all. You can only reach them from inside. That is the **private network**.

You need all three. A private room with no badge check lets every visitor in once they are inside. A strong badge check on a street door still lets anybody in the world try to get in.

One rule saves the most trouble: **no passwords for programs**. An app in Azure gets a badge of its own, a **managed identity**. Azure renews it, nobody can read it, and nothing can leak into code. This kit has worked like that since module 00.

## What changes in Fernhollow Assist

The setup `secure` already puts the search and the models behind private doors. This module explains it.

```mermaid
flowchart LR
    user([technician]) -->|open to everybody| app
    subgraph vnet[Private network]
        app[the app<br/>with its own badge] --> door[private doors]
        book[(phone book)] -.-> app
    end
    door --> search[(search)]
    door --> models[AI models]
```

| In the office | In Azure |
|---|---|
| A floor that only staff can reach | **Virtual network** (VNet): your own private addresses |
| The list at the door: who may go in | **Network security group** (NSG): rules, such as "only the app, only port 443" (the number that https uses) |
| A door inside, to one room | **Private endpoint**: a private address that leads to one Azure resource |
| The phone book of the house | **Private DNS zone**: gives the private address for the normal name of a service |

## Tasks

### Task 11.1: Write the checks at the door

**Cost:** Local | **Time:** 45 min

Open `modules/11-identity-and-security/starter/access_starter.py`. The reference answer is `solution.py`; try first. Run the tests after each part. The tests of the other parts then show up as "deselected".

**A. The badge.** Write `roles_of` and `may`: which roles does this person have, and what may they do? The badge arrives as **Base64**: text written with letters, digits and a few signs such as `=`, so that it survives every transport. `base64.b64decode(header)` turns it back, and `json.loads(...)` makes a dictionary of it.

```bash
pytest modules/11-identity-and-security/starter -x -k "role"
```

**B. The rules at the door.** Write `nsg_allows`. The rule with the lowest number wins.

```bash
pytest modules/11-identity-and-security/starter -x -k "lowest"
```

**Check it worked:** the two commands say `6 passed` and `1 passed`.

<details>
<summary>Extra: how a private network finds the right door (20 minutes)</summary>

The app always asks for the same name. The phone book decides which door it reaches:

| | From your home | From inside the private network |
|---|---|---|
| The app asks for | `x.blob.core.windows.net` | the same name |
| The public phone book says | "Look under `x.privatelink.blob.core.windows.net`" | the same |
| Who knows this second name? | The public phone book: `20.60.1.1` | The private phone book: `10.50.2.4` |
| The app arrives at | the public door, and it is closed | the private door |

If the private phone book is missing, an app inside also goes to the closed public door. The error then looks like a broken network, and the real reason is a name.

Now write `resolve`, the last function in the file. The four steps are written there.

```bash
pytest modules/11-identity-and-security/starter -x -k "zone"
```

You want to see `3 passed`. Then read the last test in `test_access_starter.py`: a private phone book can *hide* somebody else's service from you. This happens in real networks.

</details>

### Task 11.2: Review who can do what

**Cost:** Local | **Time:** 30 min

1. Open `infra/modules/roles.bicep` ([how to open a file](../00-setup-and-cost-safety/README.md#open-search-and-undo)). A `.bicep` file tells Azure what to build. This one gives out the badges. The first lines say in words who may do what. Then find four short lists: `userSearchRoles`, `appSearchRoles`, `userModelRoles` and `appModelRoles`. The **user** is the person who sets everything up. Which roles does the person have, and which does the app have?
   (**Foundry** is the place where Azure keeps its AI models.)
2. The kit has several setups, called profiles. `payg` is the normal one, and `secure` closes the public doors. In `secure`, the app has more roles. Which ones, and why? (In this file, `x ? A : B` means: if x, then A, otherwise B.)
3. Ask of each role: what is the worst thing somebody can do with it?

   | Role | Allows |
   |---|---|
   | Search Index Data Reader | Search the documents |
   | Search Index Data Contributor | Also add, change and delete documents |
   | Search Service Contributor | Change the service itself: its settings, its indexes, its keys |
   | Cognitive Services OpenAI User | Call the models |
   | Foundry User | Also use projects and agents, and read the keys of the resource |

4. Name the two weakest points of `secure`. Look also at `infra/modules/containerapps.bicep`. Search it for `external`: that is who can open the web page. Then search it for `authConfigs`, the setting that makes people sign in. Is it there?

<details>
<summary>Compare</summary>

1. The person: Search Index Data Contributor and Search Service Contributor; Cognitive Services OpenAI User and Foundry User. The app: Search Index Data Reader and Cognitive Services OpenAI User.
2. In `secure` the app also gets Search Index Data Contributor and Search Service Contributor, because your laptop cannot reach the private index, so the app builds it.
3. Search Service Contributor is the dangerous one. It can read the admin keys and change the service, for example open the public door again.
4. First: nobody has to sign in. `external: true` opens the page to the internet, and `authConfigs` is not in the file. (If you search only for `auth`, you find `Microsoft.Authorization`. That gives roles to programs. It does not ask a visitor to sign in.) The databases are private, but the web page is on the internet, and each question costs you tokens. Second: the app that faces the internet holds Search Service Contributor. Challenge C11.1 repairs both.

</details>

**Check it worked:** you found at least one of the two, and you can explain both.

## Check yourself

1. The database has no public address. Do you still need roles?
2. You created a private endpoint, and the app still uses the public address. What is missing?
3. An app needs to read a file. Somebody gives it the role Owner, "so that it works". What do you say?

<details>
<summary>Answers</summary>

1. Yes. Everybody who is already inside the network could read everything.
2. The phone book: the private DNS zone must exist, and it must be linked to the network.
3. No. Owner can change and delete everything, and it often cannot even read the file. Give the app the smallest role that can read it.

</details>

## Common mistakes

- **Private door built, public door left open.** Now you have two doors.
- **Sign-in switched on, and everybody assumes that only the team can get in.** The whole organisation can, unless you also switch on **Assignment required** for the app in Entra ID.
- **One badge for everything.** The app that answers questions does not need the right to change documents.

## Clean up

Nothing to clean up.

## Next

- **Go on:** in [module 12](../12-ai-gateway-and-cost/README.md) many teams share the models, and you control who may spend how much.
- **With Azure or a real model:** [build a private door for real](in-azure.md), a small lab for less than 1 USD.
- **For your second visit:** the [architect page](architect-depth.md), about sign-in for users, firewalls, prices, and what cannot be changed later.
- **More to build:** the [challenges](CHALLENGES.md) of this module.
