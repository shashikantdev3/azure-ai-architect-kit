#!/usr/bin/env bash
# Install one command line tool on a Linux CI runner, only if its SHA-256 hash is the one below.
#
#   bash scripts/ci/install-tool.sh bicep
#
# The hash of each file was read from the tool's GitHub release page on 2026-12-25. If a release
# file is ever replaced, the hash no longer matches and the job stops before anything runs.
# To update a tool: change version, URL and hash together. See docs/supply-chain.md.
set -euo pipefail

tool="${1:?Usage: install-tool.sh bicep|gitleaks|lychee|osv-scanner|azd}"
github="https://github.com"

case "$tool" in
  bicep) # 0.49.2, released 2026-11-06
    url="$github/Azure/bicep/releases/download/v0.49.2/bicep-linux-x64"
    sha="0ab9de90c2493f206f8281bae74f9ee2d5ed3605548dab1adf41fef185e1f7c5"
    ;;
  gitleaks) # 8.30.1, released 2026-03-21
    url="$github/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz"
    sha="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
    ;;
  lychee) # 0.24.2, released 2026-05-01
    url="$github/lycheeverse/lychee/releases/download/lychee-v0.24.2/lychee-x86_64-unknown-linux-gnu.tar.gz"
    sha="1f4e0ef7f6554a6ed33dd7ac144fb2e1bbed98598e7af973042fc5cd43951c9a"
    ;;
  osv-scanner) # 2.8.0, released 2026-12-17
    url="$github/google/osv-scanner/releases/download/v2.8.0/osv-scanner_linux_amd64"
    sha="8ef2f8645e489d8801cfa658c6e7baca2a51e8972170a09e80bedd4ccb768494"
    ;;
  azd) # 1.40.0, released 2026-11-25
    url="$github/Azure/azure-dev/releases/download/azure-dev-cli_1.40.0/azd-linux-amd64.tar.gz"
    sha="bb0fc0ac252beb55f8d6f3a8a62e45ca0bab66f782c90c67311a3c5649694ef7"
    ;;
  *)
    echo "Unknown tool: $tool" >&2
    exit 2
    ;;
esac

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
bin="${RUNNER_TEMP:-$HOME/.local}/kit-bin"
mkdir -p "$bin"

curl --fail --silent --show-error --location --retry 3 --output "$work/download" "$url"
echo "$sha  $work/download" | sha256sum --check --strict -

if [[ "$url" == *.tar.gz ]]; then
  tar -xzf "$work/download" -C "$work"
  # The archive may hold the tool in a subfolder, or name it azd-linux-amd64.
  found="$(find "$work" -type f \( -name "$tool" -o -name "$tool-linux-amd64" \) | head -n 1)"
else
  found="$work/download"
fi
[[ -n "$found" ]] || { echo "$tool is not in the archive" >&2; exit 1; }
install -m 0755 "$found" "$bin/$tool"

# Later steps of the same job find the tool on the PATH.
if [[ -n "${GITHUB_PATH:-}" ]]; then echo "$bin" >> "$GITHUB_PATH"; fi
echo "Installed $tool in $bin (hash checked)"
