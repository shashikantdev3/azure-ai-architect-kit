# Security

## Report a problem

Please do **not** open a public issue for a security problem. Use GitHub's private vulnerability reporting instead: the **Security** tab of this repo, then **Report a vulnerability**. You will get a reply within 7 days.

## Accidentally committed a secret?

1. Revoke or rotate the secret first. Removing it from Git is not enough; assume it is already copied.
2. Then tell the maintainer through a private report, and we will clean the history.

## Security baseline of this kit

- No keys: AI Search and Foundry have local (key) auth turned off. The app uses a managed identity; people use their Entra ID sign-in.
- Least privilege: the app can only read the search index (except in the secure profile, see ADR 0005).
- The `secure` profile turns off public network access to Search and Foundry and uses private endpoints.
- CI runs a secret scan (gitleaks), a "no keys" check and a workflow check (zizmor) on every pull request.
- Packages, container images, GitHub Actions and CI tools are pinned to hashes: [docs/supply-chain.md](docs/supply-chain.md).
- The threat model is in [docs/architecture/threat-model.md](docs/architecture/threat-model.md).

This is training material. Review it before you use any part of it in production.
