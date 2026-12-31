# Contributing

Thank you for helping. This kit grows through the features learners build. Most contributions are **challenge solutions**: you pick a challenge from a module, build it in your fork, prove it works, and send a pull request.

New to this? A **fork** is your own copy of the repo on GitHub, and a **pull request** is your proposal to take a change over. The [glossary](docs/glossary.md) has the other words.

**Keep your exercise answers.** The files in the `starter` folders are exercises for every learner. Fill them in on your computer or in your fork, but do not send them as a pull request. With the answers inside, the next person has nothing left to solve. The same goes for the files that a task writes to `eval/results`, unless a challenge asks for them.

Did you find a mistake in an exercise or in a `solution.py`? Please send that. It is a bug fix.

## The challenge workflow

1. **Pick a challenge** from [these ten](docs/challenges.md) or from the [full list](docs/all-challenges.md). Check the open pull requests, and the open issues with the `challenge` label, so that nobody builds the same thing twice.
2. **Claim it:** open an issue with the **Claim a challenge** template. One challenge per issue.
3. **Fork** the repo and create a branch (names below).
4. **Build it.** Keep the change focused on that one challenge.
5. **Prove it.** Run the local checks and collect the evidence the challenge's "done when" asks for (eval scores, test output, a screenshot).
6. **Tear down** anything you deployed: `azd down --force --purge`.
7. **Open a pull request** and fill in the template. Link the issue with `Closes #123`.

## Branch names

| Kind | Pattern | Example |
|---|---|---|
| Challenge | `challenge/<id>-<short-name>` | `challenge/C04.2-semantic-ranker` |
| Bug fix | `fix/<short-name>` | `fix/postprovision-retry` |
| Docs | `docs/<short-name>` | `docs/glossary-rrf` |
| New content | `content/<short-name>` | `content/module-05-tasks` |

## Local checks

You need Python 3.12 and Git. Then:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install --only-binary :all: -r requirements-dev.txt
python scripts/check.py
```

If Windows says that running scripts is disabled, see [troubleshooting](docs/troubleshooting.md#on-your-computer). On Windows with an Arm processor, use the x64 version of Python. On an Intel Mac, use Docker. Why: [supply chain safety](docs/supply-chain.md#computers-that-need-an-extra-step).

Add a package? Edit the `.in` file, not the `.txt` lock file, then run `python scripts/lock_requirements.py`. Why: [docs/supply-chain.md](docs/supply-chain.md).

`check.py` runs what CI runs, except the Bicep build and the container build (CI always runs those). If you changed Bicep and have the Bicep CLI or azd installed, also run `bicep build infra/main.bicep`.

### The .NET side

If you change `src/dotnet`, install the .NET 10 SDK (`winget install Microsoft.DotNet.SDK.10` on Windows) and run:

```bash
cd src/dotnet
dotnet build Fernhollow.slnx
dotnet test --solution Fernhollow.slnx
```

`check.py` runs these too when `dotnet` is installed. The tests include a parity test: the .NET stub must give the same answers as the Python stub in `eval/results/stub.json`. If you change the Python app's behaviour, regenerate that file and port the change to `src/dotnet`, or say in the PR that the port is left for a follow-up. How to run the .NET app: [src/dotnet/README.md](src/dotnet/README.md).

## What a good pull request has

- **One thing.** One challenge, one fix or one doc change.
- **Evidence.** For retrieval, prompt or model changes: eval scores before and after, from the same profile. For infra: what you deployed, and that teardown worked.
- **A cost label** on every new task or challenge (`**Cost:**` with Local, Free tier, Pay-as-you-go, Secure, Needs licence or Needs admin). CI fails without it.
- **No secrets.** Managed identity or Entra ID only. CI scans for keys.
- **Updated docs.** If behaviour changes: the module README, the diagram, `docs/costs.md` or a new ADR in `docs/architecture/adr/`.
- **A conventional title**, because the PR title becomes the commit message on main: `feat(rag): add semantic ranker (C04.2)`, `fix(infra): ...`, `docs(module-04): ...`.

## How reviews work

The maintainer reviews every pull request using [docs/maintainers/REVIEWING.md](docs/maintainers/REVIEWING.md), so you can read exactly what will be checked. Comments are marked **must fix** or **suggestion**. Pull requests are squash-merged.

## Where things are

| Folder | What is in it |
|---|---|
| `src/fernhollow` | The parts of the app: search, model clients, agents, safety |
| `src/api` | The web app and the chat page |
| `src/dotnet` | The same app in C# |
| `modules` | One folder per module: tasks, starter code, challenges |
| `data` | The made-up manuals, turbines and parts of Fernhollow |
| `eval` | Test questions and results |
| `infra` | The Azure setup, written in Bicep |
| `labs` | Three small Azure labs: private network, AI gateway, Cosmos DB |
| `scripts` | Small programs that you start by hand, and the checks |
| `docs` | The guides on the website |
| `tests` | Automatic tests |

## Adding a task, challenge or module

Copy [modules/_template](modules/_template/README.md). Tasks use `### Task NN.N: Title`, challenges use `### CNN.N: Title`, and both need the labelled lines shown in the template. The "add a task in 15 minutes" guide is in the template.

Every challenge carries a **Difficulty** (Starter, Intermediate, Advanced: how hard it is to build) and a **Level** (Architect, Senior, Principal: which kind of judgment it proves). Pick challenges at the level you are growing into; [docs/role-levels.md](docs/role-levels.md) explains what each level must show. CI fails if either line is missing.

## Ground rules

- Write in plain, simple English. Explain any new term in [docs/glossary.md](docs/glossary.md).
- Use only synthetic data and the fictional Fernhollow company. Never add the names or data of real organisations or people.
- Link to official docs; do not copy text or code from other repositories.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md).
