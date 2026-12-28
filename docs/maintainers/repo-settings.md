# Repository settings (maintainer applies these by hand)

Nothing here is changed automatically. Apply it once in the GitHub web UI, or with the `gh` commands shown.

## 1. Branch protection for `main`

Settings, Branches (or Rules, Rulesets), add a rule for `main`:

- Require a pull request before merging.
  - Required approvals: **1**.
  - Dismiss stale approvals when new commits are pushed.
  - Require review from Code Owners.
- Require status checks to pass before merging. Required checks (names appear after the first CI run):
  - `Lint, tests and eval (stub model)`
  - `Bicep build and lint, azure.yaml schema`
  - `Docs, links, cost labels, no keys`
  - `Secret scan`
  - `Container builds`
  - `.NET build, tests, eval and container` (new with the .NET twin. Add it to the ruleset by hand after its first green run; nothing changes the ruleset automatically.)
- Require branches to be up to date before merging.
- Require conversation resolution before merging.
- Require linear history.
- Do not allow force pushes. Do not allow deletions.
- Leave "Do not allow bypassing the above settings" off at first, so you can fix an emergency yourself.

## 2. Merge options

Settings, General, Pull Requests:

- Allow squash merging: **on**, default commit message "Pull request title".
- Allow merge commits: off. Allow rebase merging: off.
- Automatically delete head branches: on.

## 3. Pages

Settings, Pages, Source: **GitHub Actions**. The `Docs site` workflow publishes on every push to main.

## 4. Discussions

Settings, General, Features: turn on Discussions. Create categories: **Q&A** (answers enabled), **Show and tell**, **Ideas**.

## 5. Security

Settings, Code security: turn on private vulnerability reporting, the dependency graph, Dependabot alerts, and secret scanning push protection.

Settings, Actions, General:

- Workflow permissions: **Read repository contents and packages permissions**. Leave "Allow GitHub Actions to create and approve pull requests" off.
- Turn on **Require actions to be pinned to a full-length commit SHA**. Every workflow here already is.
- Fork pull requests: require approval for all outside collaborators, so that a stranger's change to a workflow never runs before you read it.

After the first green run of the `Security` workflow, add `Workflow safety (zizmor)` and `New dependencies have no known vulnerability` to the required checks in section 1.

Dependabot ([.github/dependabot.yml](../../.github/dependabot.yml)) opens at most a few grouped pull requests a month, for GitHub Actions and container images. Python and .NET packages are your own [monthly routine](monthly-updates.md). The Python image stays on 3.12 until one deliberate pull request moves the Dockerfiles, CI, `pyproject.toml` and the docs together.

## 6. Labels

Label definitions are in [.github/labels.yml](../../.github/labels.yml). With the GitHub CLI (`winget install GitHub.cli`, then `gh auth login`), from the repo root in PowerShell:

```powershell
gh label create "good first issue" --color 7057ff --description "Small and well defined, good for a first contribution" --force
gh label create "help wanted" --color 008672 --description "Maintainer would welcome a pull request" --force
gh label create "new-module" --color 1d76db --description "New module, task or challenge content" --force
gh label create "docs" --color 0075ca --description "Documentation only" --force
gh label create "free-tier" --color 0e8a16 --description "Runs on free tier Azure services" --force
gh label create "payg" --color fbca04 --description "Needs a pay-as-you-go Azure subscription" --force
gh label create "needs-licence" --color d93f0b --description "Needs a paid licence" --force
gh label create "needs-admin" --color b60205 --description "Needs a tenant or platform admin" --force
gh label create "challenge" --color 5319e7 --description "A module challenge a learner is building" --force
gh label create "difficulty: starter" --color c2e0c6 --force
gh label create "difficulty: intermediate" --color fef2c0 --force
gh label create "difficulty: advanced" --color f9d0c4 --force
gh label create "bug" --color d73a4a --force
gh label create "improvement" --color a2eeef --force
gh label create "ci" --color ededed --force
gh label create "dependencies" --color 0366d6 --force
gh label create "local" --color bfdadc --description "Runs fully on your machine, no Azure" --force
gh label create "secure" --color 5a3d1e --description "Uses the secure profile (fixed cost)" --force
gh label create "infra" --color c5def5 --description "Bicep, azd or deployment" --force
0..16 | ForEach-Object { gh label create ("module-{0:D2}" -f $_) --color ededed --force }
1..13 | ForEach-Object { gh label create "week-$_" --color f0f0f0 --force }
```

## 7. Social preview

Settings, General, Social preview: upload a 1280 x 640 image with the repo title and tagline (to do).
