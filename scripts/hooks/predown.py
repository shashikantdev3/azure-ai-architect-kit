"""azd predown hook: say what `azd down --purge` removes and what it does not."""

from __future__ import annotations

import sys

from _azd import banner, env_values, profile


def main() -> int:
    values = env_values()
    banner(f"Removing Fernhollow Assist (profile '{profile(values)}')")
    print("  'azd down --force --purge' deletes the resource group and purges soft-deleted")
    print("  Foundry (AI Services) accounts and Log Analytics workspaces, so you can redeploy")
    print("  with the same names and nothing keeps billing.")
    print()
    print("  It does NOT remove:")
    print("  - role assignments or app registrations made outside this template")
    print("  - a shared model endpoint you pointed at with AZURE_EXISTING_OPENAI_ENDPOINT")
    print("  - your local .azure folder (delete it yourself if you want a clean start)")
    print()
    print("  Check afterwards: Azure portal > Cost Management > Cost analysis, the next day.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
