# Supply chain safety

When you run this kit you also run other people's code: Python and .NET packages, container images, GitHub Actions and command line tools. This page says how the kit limits that risk, what was checked, and what is still open. It follows the advice in [Securing Python projects from supply-chain attacks](https://astral.sh/blog/securing-from-supply-chain-attacks) (Astral, 23 November 2026).

**The idea.** A name such as `python:3.12-slim` or `actions/checkout@v4` can point to different content tomorrow. A hash cannot. The kit pins what it downloads to a hash, waits a week before it takes a new release, and lets a person approve every update.

## What is pinned

| What | How | Where |
|---|---|---|
| Python packages | Exact version and SHA-256 hash of every package, including indirect ones | `requirements-dev.txt`, `src/api/requirements.txt`, `scripts/hooks/requirements.txt` |
| .NET packages | `packages.lock.json` per project; CI restores in locked mode; only nuget.org is allowed | `src/dotnet` |
| Container images | Tag for people, digest for the machine | Dockerfiles, `docker-compose.yml`, `infra/modules/containerapps.bicep` |
| GitHub Actions | Full commit hash, with the version in a comment | `.github/workflows` |
| Command line tools in CI | Version and SHA-256 hash, checked before the tool runs | `scripts/ci/install-tool.sh` |

Two more habits from the same advice:

- **Wheels only.** Packages install with `--only-binary :all:`, so installing never runs a package's own build script. pip also compares every file with the hash in the lock file and stops if one differs.
- **Cooldown.** The lock script ignores Python releases younger than 7 days, and so does Dependabot for GitHub Actions and container images. Most bad releases are found and removed before that. For .NET packages the maintainer checks the release date by hand. Security updates skip the wait.
- **One person updates the packages, once a month.** Dependabot opens no monthly pull requests for Python and .NET packages. On 25 December 2026 it opened six, and four of them left lock files that did not fit together. One also contained a release that was less than 4 days old, although its settings say 7 days. The routine is in [monthly updates](maintainers/monthly-updates.md).

## Checks that run by themselves

| Check | When | Stops a merge? |
|---|---|---|
| `scripts/check_pins.py`: everything above is still pinned | Every pull request, and in `scripts/check.py` | Yes |
| gitleaks: secrets in any commit | Every pull request | Yes |
| zizmor: unsafe GitHub Actions workflows | Every pull request, weekly | Yes |
| Dependency review: a new package with a known vulnerability | Every pull request | Yes |
| osv-scanner: locked packages against the OSV database | On main, weekly | No, it opens a red run for the maintainer |
| osv-scanner: both API images | Weekly | No, it only reports |

## What was checked by hand on 25 December 2026

| Checked | How | Result |
|---|---|---|
| 96 Python packages and 79 NuGet packages, the exact locked versions | OSV API | No known vulnerability |
| All 8 commits on main and every open pull request | Pattern search for keys, tokens, connection strings, private keys, `eval`, `exec` and shell calls | No secret and no suspicious code. The IDs found are public Azure role IDs |
| .NET images | Release notes | Version 10.0.16 of 8 December 2026, the newest security release |
| Qdrant 1.20.4 and Azurite 3.38.0 | OSV API | No known vulnerability |
| zizmor 1.33.1 on all workflows | Run on the maintainer's laptop, without its online checks | No findings |
| gitleaks 8.30.1 on 43 commits (all branches and pull requests) and on all changed files | Run on the maintainer's laptop | No secret found |
| Ollama 0.40.22 | OSV API | Advisories without a recorded fix, one of them about missing sign-in. See below |
| Operating system packages inside the images | Not checked by hand | The weekly image job reports them |

**Ollama has no sign-in.** Anyone who can reach its port can use and change its models. That is why `docker-compose.yml` opens every port on `127.0.0.1` only. Do not change that to `0.0.0.0` on a shared network.

## What each script does to your computer and your subscription

| Script | Your computer | Your Azure subscription |
|---|---|---|
| `scripts/check*.py`, `run_eval.py --profile stub` | Reads files; the eval writes one result file | Nothing |
| `scripts/start.py` | Makes the folder `.venv` in the kit, installs the packages of `requirements-dev.txt` into it, starts the API on 127.0.0.1 and opens your browser | Nothing |
| `scripts/run_local.py` | Starts the API on 127.0.0.1 | Nothing in `stub` and `local` mode. In `free` and `payg` mode it calls your search service and models |
| `run_agent.py`, `run_visit.py`, `run_quality.py`, `show_trace.py` | Print results. `run_visit.py` keeps a small file, `.visits.db` | Nothing in `stub` and `local` mode. In `payg` mode they use your search service and pay for tokens |
| `release.py` | Keeps a small record in `.releases` | As above |
| `sync_documents.py` | Keeps a ledger in `.sync` | With `--profile payg` it adds, changes **and deletes** documents in your search index |
| `run_mcp_server.py` | Listens on 127.0.0.1, port 8001 | Nothing in `stub` mode |
| `lowcode.py` | Asks the server that you name, or reads a file. With `--out` or `--save` it writes one file, without secrets | Nothing |
| `simulate_gateway.py` | Prints results | Nothing |
| `failure_drill.py` | Prints results | Nothing |
| `scripts/hooks/preprovision.py` | Prints what will be created and the cost. If `httpx` or `azure-identity` is missing, it installs both and everything they need (18 packages) | Nothing |
| `scripts/hooks/postprovision.py` | Installs the same packages, if they are still missing | Writes the sample documents to your search index; pays for a few embeddings |
| `scripts/hooks/check_profile_for_deploy.py`, `predown.py` | Print a message | Nothing |
| `scripts/lock_requirements.py` | Rewrites the lock files, using uv | Nothing |
| `scripts/ci/install-tool.sh` | Runs in GitHub Actions, not on your computer | Nothing |
| `azd up`, `azd down` | Keep settings in the `.azure` folder, which Git ignores | Create and delete the resources in [costs.md](costs.md) |

**Use a virtual environment.** The two azd hooks install exact versions into the Python that is active. Without a virtual environment they can replace versions that your other projects use.

## Computers that need an extra step

The kit installs only ready-made packages. One package, `cryptography` 50.0.2, has none for two kinds of computers (checked on PyPI on 25 December 2026):

- **Windows with an Arm processor:** install the x64 version of Python, not the Arm version.
- **A Mac with an Intel processor:** use Docker (the `local` profile). Or build this one package from source first, without the wheels-only rule. You need Rust and OpenSSL for that: see [how the project describes it](https://cryptography.io/en/latest/installation/).

Do not take an older version instead: 48.0.1 has known vulnerabilities. With the profiles `payg` and `full`, `azd up` tries the install before it creates anything, so a problem here costs nothing.

## Update something

**A Python or .NET package.** The commands are in [monthly updates](maintainers/monthly-updates.md). After you change a `.in` file, run `python scripts/lock_requirements.py`. It writes all lock files again.

**An image or an action.** Take the Dependabot pull request. It changes the tag and the digest together.

**A tool in CI.** Change the version and the hash together in `scripts/ci/install-tool.sh`. The hash is on the tool's GitHub release page.

## What this does not protect you from

- **A bad release that nobody notices for a week.** A hash proves you got the same file as everyone else, not that the file is good.
- **A stale base image.** A digest also freezes security fixes. Merge the monthly image update.
- **An old pip.** Python 3.12.10 brings pip 25.0.1, which has known security holes ([OSV](https://osv.dev/list?ecosystem=PyPI&q=pip)). Most of them need a bad package or a bad package index, so the hashes lower the risk. Update it anyway inside your virtual environment: `python -m pip install --upgrade pip`.
- **Tools you install yourself:** azd, the Azure CLI, Python, Docker, VS Code extensions. Get them from the official source and keep them updated.
- **Models.** `docker compose` pulls Ollama models by name, not by hash.
- **The GitHub runner.** The kit trusts the `ubuntu-latest` image.

If you find a problem, please report it privately: [SECURITY.md](https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/SECURITY.md).
