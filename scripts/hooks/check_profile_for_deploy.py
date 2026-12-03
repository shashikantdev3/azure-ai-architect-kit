"""azd prepackage hook for the api service: stop early in the free profile.

The free profile deploys no Container App, so there is nothing to deploy the API to.
"""

from __future__ import annotations

import sys

from _azd import env_values, profile


def main() -> int:
    if profile(env_values()) == "free":
        print("The free profile has no Container App, so 'azd deploy' has nothing to do.")
        print("Use 'azd provision', then run the API locally (docs/deployment-guide.md).")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
