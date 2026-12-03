"""azd preprovision hook: check the settings and say what will be created and what it costs.

It never changes anything. It stops early with a clear message when a setting is wrong.
"""

from __future__ import annotations

import sys

from _azd import banner, env_values, profile

PROFILES = {
    "free": (
        "Free tier services only: AI Search Free, Log Analytics, Application Insights.",
        "No models in Azure. Run the API on your machine with Ollama or Foundry Local.",
        "Expected cost: about 0 USD (free tier limits apply; a budget alert is created).",
    ),
    "payg": (
        "Adds Microsoft Foundry (gpt-5.4-mini + text-embedding-3-small), Container Registry",
        "Basic and Container Apps. Needs a subscription with model quota, or your own endpoint.",
        "Expected cost: about 5 USD a month idle plus model tokens. Tear down after each session.",
    ),
    "secure": (
        "payg plus a VNet, private endpoints, AI Search Basic, public access off.",
        "This has a FIXED cost of roughly 100 to 200 USD a month while it exists.",
        "Deploy, test and tear down on the same day.",
    ),
    "full": (
        "payg with production-sized defaults: AI Search Basic with 2 replicas, at least 1 app",
        "replica (no cold start), up to 10 replicas, no log cap, budget alert at 1000.",
        "Expected cost: roughly 200 USD a month or more before usage. Every size is configurable.",
    ),
}
REGIONS = ("eastus", "swedencentral")
PROVISIONED = ("GlobalProvisionedManaged", "DataZoneProvisionedManaged", "ProvisionedManaged")


def review(values: dict[str, str]) -> tuple[bool, list[str]]:
    """Return (ok, lines to print). Pure function, so it is easy to test."""
    name = profile(values)
    location = (values.get("AZURE_LOCATION") or "").lower()
    if name not in PROFILES:
        return False, [
            f"DEPLOYMENT_PROFILE must be one of {', '.join(PROFILES)} (got '{name}').",
            "Fix it with:  azd env set DEPLOYMENT_PROFILE payg",
        ]
    if location and location not in REGIONS:
        return False, [
            f"Region '{location}' is not supported by this kit. Use one of: {', '.join(REGIONS)}.",
            "East US 2 cannot take new AI Search services right now (checked 2026-12-03).",
        ]

    lines = [f"Profile '{name}' in {location or '(region not set)'}", *PROFILES[name]]
    if name == "free":
        lines += ["", "Tip: run 'azd provision' (not 'azd up'), then run the API locally."]

    existing_ai = values.get("AZURE_EXISTING_OPENAI_ENDPOINT", "")
    existing_search = values.get("AZURE_EXISTING_SEARCH_ENDPOINT", "")
    if existing_ai:
        lines += ["", f"Bring your own models: {existing_ai} (no models will be deployed)."]
        chat = values.get("AZURE_AI_CHAT_DEPLOYMENT", "chat")
        emb = values.get("AZURE_AI_EMBEDDING_DEPLOYMENT", "embedding")
        lines.append(f"  Deployment names used: chat='{chat}', embedding='{emb}'.")
        if not values.get("AZURE_EXISTING_AI_RESOURCE_ID"):
            lines.append("  No resource ID given: ask the owner to grant your app identity")
            lines.append(
                "  'Foundry User' and 'Cognitive Services OpenAI User' (ID printed later)."
            )
    if existing_search:
        lines += ["", f"Bring your own search: {existing_search} (no search service created)."]
        if not values.get("AZURE_EXISTING_SEARCH_RESOURCE_ID"):
            lines.append("  No resource ID given: ask the owner to grant you 'Search Index Data")
            lines.append("  Contributor' + 'Search Service Contributor', and the app 'Reader'.")
    if name == "secure" and (existing_ai or existing_search):
        lines += [
            "",
            "Note: private endpoints are created only for NEW resources. Existing resources",
            "keep their own network settings; make sure the app can reach them.",
        ]
    if values.get("AZURE_AI_CHAT_DEPLOYMENT_TYPE", "") in PROVISIONED:
        lines += [
            "",
            "WARNING: provisioned throughput (PTU) is billed per hour whether you use it or not.",
            "Check the minimum PTUs and the hourly price for your model before you continue.",
        ]
    if values.get("ENABLE_BUDGET", "true").lower() == "false":
        lines += ["", "Budget alerts are OFF. Watch costs in Cost Management yourself."]
    lines += ["", "Remove everything later with:  azd down --force --purge"]
    return True, lines


def main() -> int:
    ok, lines = review(env_values())
    if not ok:
        for line in lines:
            print(line)
        return 1
    banner(f"Fernhollow Assist: {lines[0]}")
    for line in lines[1:]:
        print(f"  {line}" if line else "")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
