# Deploy Slovíčka

The app is a static PWA. There is no backend, database, or secret in the runtime. That makes three deployment paths easy:

1. **GitHub → GHCR → Portainer/Traefik** — recommended for the NAS.
2. **GitHub Pages** — a public demo URL.
3. **Local Docker Compose** — a quick check.

## Current state

The private repo **`rplevka/slovicka` exists**. The app, the Python toolkit, and the docs are pushed:

```
remote main = b3639dd33b22d7680f0b5b259266707784b1ce66
```

The write deploy key `opencode nas` is added, and non-workflow pushes work. The deployment commit is still local because GitHub refuses **any** ref update that adds `.github/workflows/*` without the `workflow` scope. The deploy key does **not** bypass that restriction, contrary to the first assumption.

Local `main` is ahead by the deployment commit and the doc updates. The remote `main` is `b3639dd`.

### To finish the push

Use a classic PAT with **`repo` + `workflow`** scopes (or a fine-grained PAT with **Contents: read and write** and **Workflows: read and write**):

```bash
cd /workspace/slovicka
git remote set-url origin https://github.com/rplevka/slovicka.git
git push -u origin main
# username: rplevka
# password: the PAT
```

This is a fast-forward from the current remote `main`; no force-push is needed.

Alternatively, if the OpenCode GitHub OAuth app can be re-authorized with the `workflow` scope, the push works without a PAT.

Do not commit the token. The repo has no credentials.

## Path 1: GHCR + Portainer/Traefik (recommended)

### What the workflows do

- `.github/workflows/ci.yml` — app tests/build and Python assetgen tests.
- `.github/workflows/publish-image.yml` — builds the Docker image and pushes:
  ```
  ghcr.io/rplevka/slovicka:latest
  ghcr.io/rplevka/slovicka:sha-<commit>
  ```
- `.github/workflows/pages.yml` — deploys the static build to GitHub Pages.

### GHCR package visibility

The package is private by default. Choose one:

- **Public package:** GitHub → your profile → **Packages** → `slovicka` → **Package settings** → **Change visibility** → Public.
- **Private package:** in Portainer, **Registries → Add registry** → Custom registry `ghcr.io`, username `rplevka`, password a PAT with `read:packages`.

### Portainer stack

Use `portainer-stack.yml` from this repo. In Portainer:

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

If you do **not** use Traefik, remove the labels and `traefik` network, then uncomment:

```yaml
ports:
  - "8080:80"
```

### Updating

```bash
git push
```

The `publish image` workflow pushes a new `latest`; in Portainer, **Redeploy** the stack (or use a webhook) to pull it.

## Path 2: GitHub Pages

The app is base-path aware. The Pages workflow sets `VITE_BASE` from `actions/configure-pages`, so it works at:

```
https://rplevka.github.io/slovicka/
```

Enable it in **Settings → Pages → Build and deployment → Source: GitHub Actions**, then run the `deploy pages` workflow.

The PWA manifest uses relative URLs, and the service worker computes its scope from `self.registration.scope`, so the same build works at `/` and `/slovicka/`.

## Path 3: local Docker

```bash
cd /workspace/slovicka
docker compose up --build
# http://localhost:8080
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
| Pages 404 on JS/CSS | Ensure Pages source is **GitHub Actions** and the workflow set `VITE_BASE` |
| `slovicka.lan` does not resolve | Add the DNS record on the router/NAS; check Traefik labels and network |
| Audio does not start | First tap is required by browser autoplay rules; the `Začít`/`Hrát` buttons provide it |
| Old image/audio after redeploy | Redeploy the stack; the service worker is network-first for assets. If needed, bump `CACHE` |
| ARM NAS | Add `linux/arm64` to `platforms` in `.github/workflows/publish-image.yml`, or build locally with `docker compose build` |

## Security notes

- The app is static: no accounts, ads, analytics, or personal data.
- Traefik terminates TLS; nginx adds `nosniff`, `Referrer-Policy`, and `Permissions-Policy`.
- The asset toolkit is build-time only. The game never calls an LLM or image service at runtime.
- The current speech is a beep and the current art is a placeholder; this is a loop-test build, not the final child experience.
