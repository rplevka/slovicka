# Deploy Slovíčka

The app is a static PWA. There is no backend, database, or secret in the runtime. That makes two deployment paths easy:

1. **GitHub → GHCR → Portainer/Traefik** — recommended for the NAS.
2. **Local Docker Compose** — a quick check.

## Path 1: GHCR + Portainer/Traefik (recommended)

### What the workflows do

- `.github/workflows/ci.yml` — lint, typecheck, unused-dependency checks, tests, build, frozen lockfile verification, 7-day dependency release-age gate, secret scanning, vulnerability scanning, and container build/image scan. Runs on PRs, pushes to `main`, weekly schedule, and manual dispatch.
- `.github/workflows/publish-image.yml` — waits for CI, then builds and pushes the Docker image:
  ```
  ghcr.io/rplevka/slovicka:latest
  ghcr.io/rplevka/slovicka:sha-<commit>
  ```
- `.github/workflows/dependabot-auto-merge.yml` — arms auto-merge for verified Dependabot PRs after CI succeeds; workflow-file updates still require manual merge.
- Supply-chain controls and time-boxed exceptions are documented in [`docs/decisions/2027-01-01-ci-cd-supply-chain.md`](docs/decisions/2027-01-01-ci-cd-supply-chain.md).

### GHCR package visibility

The package is private by default. Choose one:

- **Public package:** GitHub → your profile → **Packages** → `slovicka` → **Package settings** → **Change visibility** → Public.
- **Private package:** in Portainer, **Registries → Add registry** → Custom registry `ghcr.io`, username `rplevka`, password a PAT with `read:packages`.

### Portainer stack

Use `portainer-stack.yml` from this repo. If the GHCR package is private and you do not want to add a registry credential, deploy `portainer-stack.build.yml` instead; Portainer builds the image on the host from this repository.

In Portainer:

1. **Stacks → Add stack**.
2. Name: `slovicka`.
3. Build method: **Repository** (point it at `rplevka/slovicka`, compose path `portainer-stack.yml`) or paste the file.
4. Optional environment:
   ```
   SLOVICKA_IMAGE=ghcr.io/rplevka/slovicka:latest
   ```
5. Deploy.

The stack expects:

- the external `traefik` network (same as `kidstracker`),
- a DNS record `slovicka.lan` pointing at the NAS/Portainer host,
- the existing `*.lan` Traefik certificate.

It exposes the app on `https://slovicka.lan`. Change the hostname in `portainer-stack.yml` if you prefer another name.

The stack also publishes port `8082` for a direct LAN URL:

```text
http://nas.lan:8082
```

PWA install and offline mode need the HTTPS URL. If you do **not** use Traefik, remove the labels and `traefik` network; the port mapping remains.

### Updating

```bash
git push
```

The `publish image` workflow pushes a new `latest`; in Portainer, **Redeploy** the stack (or use a webhook) to pull it.

## Path 2: local Docker

Published image:

```bash
cd /workspace/slovicka
docker compose up
# http://localhost:8080
```

Build from source:

```bash
docker compose -f compose.build.yaml up --build
```

The image is a multi-stage build: Node 24 builds the Vite app, nginx serves `dist`.

## Updating assets

The app reads the manifests in `public/assets/`, so WAV/SVG can be replaced by MP3/WebP without app changes.

Regenerate the current mock assets:

```bash
cd tools/assetgen
.venv/bin/assetgen all --provider mock \
  --manifest ../../public/content/zemedelske-stroje.json \
  --out ../../public/assets
```

When the TTS endpoint is available, set `TTS_PROVIDER=http` and the `TTS_*` variables in `tools/assetgen/.env`, then regenerate. Commit the new files.

The service worker uses **network-first** for `/assets/` and `/content/`, so refreshed assets are picked up when online. It falls back to cache offline. If you make a breaking cache change, bump `CACHE` in `public/sw.js` (`slovicka-v2` now).

## Troubleshooting

| Symptom | Fix |
|---|---|
| Portainer: `denied` pulling GHCR | Make the package public, or add a `ghcr.io` registry with a `read:packages` PAT |
| `slovicka.lan` does not resolve | Add the DNS record on the router/NAS; check Traefik labels and network |
| Audio does not start | First tap is required by browser autoplay rules; the `Začít`/`Hrát` buttons provide it |
| Old image/audio after redeploy | Redeploy the stack; the service worker is network-first for assets. If needed, bump `CACHE` |
| ARM NAS | Add `linux/arm64` to `platforms` in `.github/workflows/publish-image.yml`, or build locally with `docker compose build` |

## Security notes

- The app is static: no accounts, ads, analytics, or personal data.
- Traefik terminates TLS; nginx adds `nosniff`, `Referrer-Policy`, and `Permissions-Policy`.
- The asset toolkit is build-time only. The game never calls an LLM or image service at runtime.
- The current speech is a beep and the current art is a placeholder; this is a loop-test build, not the final child experience.
