# Slovíčka

Initial version of the Czech vocabulary game for a 5–6-year-old native speaker. The first topic is **Zemědělské stroje**: 16 words on a 4×4 board.

The app is a static React PWA. It ships mock speech (WAV beeps) and placeholder SVG art so the loop can be tested before real assets exist.

## Run

```bash
npm install
npm run dev
```

Open the printed URL. For a production build:

```bash
npm run build
npm run preview
```

Tests:

```bash
npm test
```

## Deploy

See [`DEPLOY.md`](DEPLOY.md). The prepared paths are:

- GitHub Actions → GHCR → Portainer stack behind the existing `traefik` network (`slovicka.lan`);
- GitHub Pages at `https://rplevka.github.io/slovicka/`;
- local Docker: `docker compose up --build`.

The Docker image is a multi-stage build: Node 24 builds the Vite app, nginx serves `dist`.

## Current scope

- One topic: **Zemědělské stroje**, 16 words, 4×4 board.
- Development/test mode: add `?words=8` to the URL for the 8-word 4×2 slice.
- Hear the word, see the written word, tap the matching picture.
- Three attempts per word, then reveal; no score, no timer.
- Adaptive hints:
  - first wrong: names the chosen card and re-asks the target — "To je kombajn. Kde je traktor?";
  - second wrong: plays one short fact as a hint — "Traktor tahá pluh.";
  - third wrong: reveals the correct card and moves on;
  - tapping the same wrong card twice does not burn a fresh attempt.
- Quit confirmation, mute, progress dots, completion celebration.
- PWA manifest and a service worker; assets are cached on first use.
- No accounts, ads, tracking, or external links.

## Assets

The app expects:

```
public/content/zemedelske-stroje.json
public/assets/images/images-manifest.json
public/assets/audio/tts-manifest.json
public/assets/images/zemedelske-stroje/*.svg
public/assets/audio/zemedelske-stroje/*.wav
public/assets/audio/categories/*.wav
public/assets/audio/ui/*.wav
```

Generate or regenerate the mock assets with the Python toolkit:

```bash
cd tools/assetgen
.venv/bin/assetgen all --provider mock \
  --manifest ../../public/content/zemedelske-stroje.json \
  --out ../../public/assets
```

When a real TTS endpoint is available, set `TTS_PROVIDER=http` and the `TTS_*` variables in `tools/assetgen/.env`, then run the same command with `--skip-images --skip-animations` (or regenerate everything). The app reads the manifests, so file formats can change from WAV/SVG to MP3/WebP without app changes.

## Structure

```
src/
  App.tsx                 screens, audio choreography, adaptive hints
  game/reducer.ts         pure game state machine
  game/reducer.test.ts    unit tests
  game/shuffle.ts         Fisher–Yates + seeded RNG for tests
  game/content.ts        loads content and asset manifests
  game/audio.ts           Howler-based single-channel audio
  components/             welcome, menu, intro, board, completion, quit dialog
public/
  content/                game content
  assets/                 mock speech and art
  icons/                  app icon
  manifest.webmanifest    PWA manifest
  sw.js                   offline cache
tools/assetgen/           Python 3.14 asset generation toolkit
docs/                     vision, word list, design doc
```

## Questions and LLM

The initial app uses static prompts plus adaptive feedback. Runtime LLM generation is intentionally not in the main loop: for a 5–6-year-old it adds latency, cost, failure modes, moderation, privacy exposure, and loss of offline play.

The reliable next step is **build-time variant generation**: an LLM (or a human) produces a small pool of prompt variants and hints per word, a native speaker reviews them, TTS generates the audio, and the app picks a variant per session. The content model already has optional `promptVariants` and `hint` fields. A future `variants` command in `tools/assetgen` can use the same `mock` / `manual` / `http` pattern.

A parent-enabled online "AI coach" can be a later experiment, not the default experience.

## Next steps

1. Child-test the mock build; watch the loop, the 4×4 board, and the hint ladder.
2. Replace mock speech and SVG placeholders with reviewed audio and illustrations.
3. Decide whether 16 words on 4×4 is comfortable for the child; the 8-word 4×2 slice remains a test mode.
4. Add the remaining topics.
5. Test the PWA install and offline mode on the target tablet.
