# CI/CD and supply-chain hardening — decision log

**Date:** 2027-01-01
**Owner:** rplevka (repository owner)
**Next review:** 2027-07-01
**Scope:** GitHub Actions CI, GHCR publishing, dependency updates, branch protection, container runtime

## Decisions

### Reproducible installs

- Node dependencies are locked by `package-lock.json` and installed with `npm ci`; CI fails if `package.json` or `package-lock.json` changes during install.
- Python dependencies are locked by `tools/assetgen/uv.lock` and installed with `uv sync --locked --extra dev`; CI fails if `pyproject.toml` or `uv.lock` changes during install.
- Tool versions are pinned: Node `26.15.1` (`.nvmrc`, Node 26 Lithium LTS), Python `3.14.11` (`.python-version`), uv `0.14.0`, and third-party GitHub Actions by full commit SHA.
- Docker base images are pinned by immutable digest (`node:26-alpine`, Chainguard `nginx`, `python:3.13-alpine` for the local art preview).

### Update quarantine (7 days)

- npm: `.npmrc` sets `min-release-age=7`.
- uv: `tools/assetgen/pyproject.toml` sets `[tool.uv] exclude-newer = "7 days"`.
- Dependabot: `cooldown.default-days: 7` for npm, uv, github-actions, docker, and docker-compose; npm/uv major updates wait 30 days.
- CI: `scripts/check-governance.py` validates the publish/upload time of every locked npm and Python package version against the 7-day cutoff. Exceptions must be explicit, scoped, owned, reasoned, and time-boxed in `scripts/security-exceptions.json`; expired or incomplete entries fail CI.

### Vulnerability and secret scanning

- Secrets: gitleaks v8 via `gitleaks/gitleaks-action` v3.0.0; full-history scan on PR, push, weekly schedule, and manual dispatch.
- npm: `npm audit --audit-level=high` blocks high/critical findings.
- Python: `pip-audit` against the exported locked requirements; active vulnerability exceptions are passed as `--ignore-vuln` flags generated from `scripts/security-exceptions.json`.
- Containers/config: Trivy v0.77.0 via `aquasecurity/trivy-action` v0.36.0; scans the built runtime image and infrastructure configuration on high/critical findings.
- Scans run on PRs and default-branch pushes, weekly on schedule, and via manual `workflow_dispatch`.

### Dependency hygiene

- npm: `knip --dependencies` checks for unused direct dependencies and unlisted/unresolved dependencies.
- Python: `deptry .` checks for unused, missing, and transitive dependency issues; dev-only tool dependencies are explicitly ignored in `pyproject.toml`.
- Both checkers are pinned in their lockfiles.

### Least privilege and runtime image

- Workflows use top-level `permissions: {}` and job-level read-only permissions; only the isolated `publish` job gets `packages: write`. No application/deployment secrets are exposed to install, build, or PR jobs.
- The runtime image uses a multi-stage build with Chainguard `nginx` (no package manager or shell), runs as UID `65532`, listens on non-privileged port `8080`, and contains only the built static files and nginx config.
- Compose/Portainer mappings were updated from container port `80` to `8080`; public URLs and ports are unchanged.

### Automated updates and auto-merge

- Dependabot is configured for npm, uv, github-actions, docker, and docker-compose with weekly schedules, 7-day cooldown, grouped minor/patch updates, separate major updates, and automatic rebasing (Dependabot default). The build stage and `.nvmrc` are aligned on Node 26 Lithium LTS; major Docker updates require manual review.
- `dependabot-auto-merge.yml` runs on `workflow_run` completion of CI, never checks out PR code, verifies the PR author is `dependabot[bot]`, the PR is open against the default branch in this repository, the immutable head SHA matches, and all commits are authored solely by Dependabot. It skips workflow-file changes and major-version group PRs, then arms rebase auto-merge for routine updates; branch protection required checks gate the actual merge.
- Repository setting `allow_auto_merge` and `delete_branch_on_merge` enabled; `main` branch protection requires a PR and the CI status checks (`web`, `assetgen`, `dependency-age`, `container`, `security`).
- Open PR check before opening this change: no open PRs on 2027-01-01.

## Documented exceptions

| # | Exception | Owner | Expires / review | Reason / mitigation |
|---|---|---|---|---|
| 1 | Dependabot security-update PRs are not delayed by Dependabot `cooldown` (GitHub platform behavior). | rplevka | 2027-07-01 | CI release-age gate still rejects any lockfile package younger than 7 days. A fix younger than 7 days requires an explicit `release-age` entry in `scripts/security-exceptions.json` with owner, reason, and expiry; Dependabot auto-merge still waits for all required checks. |
| 2 | Dependabot auto-merge skips PRs that touch `.github/workflows/`; those need a manual merge. | rplevka | 2027-07-01 | GitHub does not let `GITHUB_TOKEN` merge workflow-file changes, and no PAT/GitHub App automerge token is configured. The workflow logs a notice and leaves the PR open; all workflow changes are reviewed manually. |
| 3 | Pillow `13.0.0` has moderate advisory `CVE-2026-137940` (`GHSA-rr9w-vmjp-9cg9`) with no fixed release. | rplevka | 2027-03-31 | Pillow is a build-time asset-toolkit dependency only, not in the runtime app; the vulnerable `ImageMath` path is not used. Tracked in `scripts/security-exceptions.json`; remove when a fixed release is available. |
| 4 | `compose.art-preview.yaml`'s own `ghcr.io/rplevka/slovicka` is ignored by Dependabot docker-compose updates. | rplevka | 2027-07-01 | The app image is published by this repository's own workflow; only third-party base images in the compose files should be updated by Dependabot. |
| 5 | TypeScript major updates are ignored by Dependabot (`typescript` > 6.x deferred). | rplevka | 2027-07-01 | `typescript-eslint@8.77.0` has peer range `typescript >=4.8.4 <6.1.0`; TypeScript 7.x cannot install without breaking lint tooling. Revisit when `typescript-eslint` supports TypeScript 7. |

## Verification

- `npm run lint`, `npm run typecheck`, `npm run check:unused`, `npm test`, `npm audit --audit-level=high`, and `npm run build` run in the `web` job.
- `uv sync --locked --extra dev`, Ruff, `deptry`, `pytest`, and `pip-audit` run in the `assetgen` job.
- `scripts/check-governance.py` runs in the `dependency-age` job.
- Container build + Trivy image scan run in the `container` job; gitleaks + Trivy config scan run in the `security` job.
- All checks run on PRs and default-branch pushes, weekly on schedule, and manually via workflow dispatch.
