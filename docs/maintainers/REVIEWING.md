# Reviewing pull requests

A guide for the maintainer (and anyone helping review). Contributors can read it too, so they know exactly what is checked.

## Before you read the code

1. **CI is green.** If not, ask the author to fix it first. Do not review red PRs in depth.
2. **Scope is one thing.** One challenge, one fix, or one doc change. If it mixes several, ask to split it.
3. **The issue is linked** (`Closes #123`) for challenge PRs.
4. **The PR template is filled in**, including the profile tested on and the approximate cost.

## Review checklist

| Area | What to check | Must fix if... |
|---|---|---|
| **Cost label** | Every new task or challenge has `**Cost:**` with a valid label. Cost claims are realistic. | Missing label (CI catches this), or a paid resource labelled Free tier |
| **Cost of the change** | New Azure resources: tier, idle cost, added to `docs/costs.md`. Expensive resources behind a flag and off by default. | A new always-on paid resource is on by default |
| **Security** | No keys, connection strings or tokens. New Azure access uses managed identity and a role with least privilege. Local auth stays off. | Any secret, any `api-key`, any `disableLocalAuth: false`, any Owner or Contributor role for the app |
| **Tests** | New logic has unit tests. Tests run without network (use fake transports or the stub model). | Logic with no test, or tests that need Azure |
| **Eval evidence** | Retrieval, prompt or model changes come with eval results before and after, same profile, same golden set. | Claims of "better" with no numbers |
| **Teardown** | If the author deployed, they ran `azd down --force --purge`. New resources are inside the resource group (so teardown removes them). | Resources created outside the resource group with no cleanup |
| **Infra** | Bicep builds in CI; new parameters are documented in `docs/profiles.md`; profiles still work (free stays free). | Breaks a profile or changes defaults without a note |
| **Docs and diagram** | Module README, Mermaid diagram, ADR (for a real design decision), glossary for new terms. | Behaviour change with no doc change |
| **Plain English** | Short sentences, no unexplained jargon, no em dashes. | Hard to follow for the target learner |
| **Privacy** | Only synthetic data and the fictional Fernhollow company. No names or data of real organisations or people. | Any real organisation data or names |
| **Originality** | No copied code or text from other repos; links to official docs instead. | Copied content |

## Giving feedback

- Start with what is good. Learners are building in public.
- Mark every comment as **must fix** or **suggestion**. Suggestions never block the merge.
- Be specific: say what to change and why, and link the rule or doc.
- Ask questions when unsure ("What happens if the index is empty here?") instead of guessing.
- Review within 3 working days. If you need longer, say so on the PR.

## When to request changes

Request changes only for a **must fix** item from the checklist. For suggestions, comment and approve.

If the author has not replied for 14 days, comment once. After 30 days, close the PR with a friendly note; it can be reopened.

## Merge rules

- **Squash and merge only.** One commit per PR on main.
- The squash commit title follows [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary (challenge ID)`.
  - Types: `feat`, `fix`, `docs`, `test`, `ci`, `infra`, `refactor`, `chore`.
  - Examples: `feat(rag): add semantic ranker (C04.2)`, `docs(module-00): clarify teardown`, `infra(search): add replica parameter`.
- Edit the title before merging if needed. Keep `Co-authored-by` lines GitHub adds for the contributors.
- Delete the branch after merging.
- After merging a challenge solution, add the pull request to its line in [docs/all-challenges.md](../all-challenges.md). If it is one of the ten in [docs/challenges.md](../challenges.md), put another one there.

## After merging infra changes

Infra changes are only proven by a real deployment. Run the **Deploy test** workflow (profile `payg`) when convenient, and record the result in the [verification log](verification-log.md).
