# Monthly updates (maintainer)

About 20 minutes, once a month. Python and .NET packages are updated here, in one pull request each. Dependabot does the rest: GitHub Actions and container images.

**Why not Dependabot?** The kit has three Python lock files and four .NET lock files that must agree. Dependabot changes some of them and forgets others, so its pull requests fail the checks. `scripts/check_pins.py` and the .NET build are right to stop them.

## Python packages

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). Run this in the folder of the kit, with the virtual environment active:

```powershell
python scripts/lock_requirements.py --upgrade
pip install --require-hashes --only-binary :all: -r requirements-dev.txt
python scripts/check.py
```

The script takes the newest releases that are at least 7 days old and fit the ranges in the `.in` files. It writes all three lock files. Read the list of changed versions before you commit: `git diff --stat` and `git diff requirements-dev.txt`.

**You should see:** a last line that ends with `0 failed`. Two lines may say `skipped`, if .NET or Bicep is not installed; then CI runs those checks. If a test fails, find the package, put a limit such as `<1.2` in the `.in` file with a comment, and run the script again without `--upgrade`.

## .NET packages

```powershell
dotnet list src/dotnet/Fernhollow.slnx package --outdated
```

1. Look up the release date on nuget.org. Skip versions younger than 7 days.
2. Change the versions in `src/dotnet/Directory.Packages.props`.
3. Write all lock files again, then build and test:

   ```powershell
   dotnet restore src/dotnet/Fernhollow.slnx --force-evaluate
   python scripts/check.py
   ```

## A security update

Dependabot still opens a pull request when a locked package has a known vulnerability. Take it as a message, not as the fix:

- **Python:** raise the lower limit in the `.in` file, for example `fastapi>=0.168.4,<1`. Then run `python scripts/lock_requirements.py --cooldown-days 0`. Without `--upgrade`, the other versions stay as they are.
- **.NET:** steps 2 and 3 above, without the wait.

Merge your own pull request. Dependabot closes its one when the new version is on `main`.

## Images and actions

Take the Dependabot pull request when all checks are green. It changes the tag and the digest together.
