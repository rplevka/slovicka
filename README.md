# Slovíčka

Initial version of the Czech vocabulary game for a 5–6-year-old native speaker. The app has seven topics: **Farma**, **Doprava a cestování**, **Protiklady**, **Příroda a počasí**, **Doma a domácnost**, **Jídlo a vaření**, and **Oblečení a oblékání**, each 32 words on a 4×4 board.

The app is a static React PWA. It ships generated Czech speech (MP3): the original Farma, Doprava, Příroda and Doma cards use ElevenLabs **Kristýna** on `eleven_v4` (475 clips), while the remaining 1,222 clips currently use the temporary Azure **Vlasta** fallback and are marked `tbd` in `public/assets/audio/tts-manifest.json` for regeneration with Kristýna when credits are available (see `docs/audio-todo-kristyna.md`; Jídlo also waits for the free ElevenLabs quota reset on 2027-01-30). It ships hand-inked watercolor illustrations for all 224 words. **Protiklady** uses the approved clean-white botanical-lithograph technique; **Farma** and **Doprava** still use the earlier aged-paper set; **Příroda** uses a realistic natural-history watercolor set; **Doma** uses a warm home watercolor set on clean bright paper with no aged-paper treatment; **Jídlo** uses a warm kitchen/food watercolor set on clean bright paper; **Oblečení a oblékání** uses a clean bright paper contemporary clothing watercolor set. Protiklady uses paired scenes with shared reference objects.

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
- local Docker: `docker compose up` for the published image, or `docker compose -f compose.build.yaml up --build` from source.

The Docker image is a multi-stage build: Node 26 builds the Vite app, nginx serves `dist`.

## Current scope

- Seven topics: **Farma**, **Doprava a cestování**, **Protiklady**, **Příroda a počasí**, **Doma a domácnost**, **Jídlo a vaření**, and **Oblečení a oblékání**, each currently 32 words.
- **Each round draws 10 random cards** from the topic pool by default. The pre-game **Nastavení** panel on the topic intro lets you choose 8, 10, 12, or 16 cards per round, hide solved cards, or keep solved cards in full color. Progress dots show green for correct and red for revealed answers. Each active topic now has 32 words so random rounds have more variety.
- Development/test mode: add `?words=8` to the URL for the 8-word 4×2 slice.
- Before each round, choose **Podle slova** or **Podle popisu** on the category intro.
- **Podle slova** shows and speaks the target word (`Kde je traktor?`); the child taps the matching picture. The fact is played as a hint after the second miss.
- **Podle popisu** hides the target word and plays a description instead. Every word has three descriptions; the first is the assignment and each miss plays the next one.
- **Protiklady** uses the same two modes with one twist: the prompt names or describes one card, and the child must find its opposite. Example: “Najdi protiklad ke smutnému chlapci.” → tap `veselý kluk`. Both cards stay on the board. Word mode rotates four ways to ask (`Najdi protiklad k…`, `Který obrázek je opakem…?`, `Ukaž mi opačný obrázek k…`, `Co je protikladem…?`); description mode rotates three instructions (`Najdi protiklad.`, `Najdi opak.`, `Ukaž opačný obrázek.`). In description mode, every clue names the cue card's property (size, length, temperature, etc.) so it cannot be mistaken for its opposite.
- **Příroda a počasí** mixes nouns, verb phrases, and adjective phrases. Verb phrases use a natural prompt and custom feedback: `prší` → “Kde prší?”, `fouká vítr` → “Kde fouká vítr?”, `roste květina`, `padá list`; adjective phrases are concrete: `mokrá tráva`, `studený sníh`.
- **Doma a domácnost** mixes household nouns, verbs, and descriptive phrases: `zametání` → “Kde se zametá?”, `uklízet` → “Kde se uklízí?”, `odpočinek` → “Kde si dáš odpočinek?”; adjective phrases are concrete: `pohodlné křeslo`, `uklizený pokoj`, `rozbitý hrneček`.
- **Jídlo a vaření** mixes food and kitchen nouns, cooking verbs, and descriptive phrases: `vařit` → “Kde se vaří?”, `smažit` → “Kde se smaží?”, `péct` → “Kde se peče?”, `krájet` → “Kde se krájí?”; adjective phrases are concrete: `sladký med`, `kyselý citron`.
- **Oblečení a oblékání** mixes clothing nouns, verbs, and descriptive phrases: `oblékat` → “Kde se obléká?”, `zapínat` → “Kde se zapíná?”, `zavazovat` → “Kde se zavazuje?”, `svlékat` → “Kde se svléká?”; adjective phrases are concrete: `pruhované tričko`, `mokrá bunda`.
- Three attempts per word, then reveal; no score, no timer. Every miss counts, including tapping the same card twice.
- Feedback is varied: five praise phrases and four retry phrases, chosen at random. A miss never names the card the child tapped.
- On a correct answer or reveal, the app shows the target word, speaks it, and plays its fact.
- After the feedback, a random next-round phrase and a pause separate it from the next clue.
- Quit confirmation, mute, progress dots, completion celebration.
- PWA manifest and a service worker; assets are cached on first use.
- No accounts, ads, tracking, or external links.

## Assets

The app expects:

```
public/content/topics.json
public/content/zemedelske-stroje.json
public/content/doprava.json
public/content/protiklady.json
public/content/priroda.json
public/content/doma.json
public/content/jidlo.json
public/content/obleceni.json
public/assets/images/images-manifest.json
public/assets/audio/tts-manifest.json
public/assets/images/zemedelske-stroje/*.webp
public/assets/images/doprava/*.webp
public/assets/images/protiklady/*.webp
public/assets/images/priroda/*.webp
public/assets/images/doma/*.webp
public/assets/images/jidlo/*.webp
public/assets/images/obleceni/*.webp
public/assets/audio/zemedelske-stroje/*.mp3
public/assets/audio/doprava/*.mp3
public/assets/audio/protiklady/*.mp3
public/assets/audio/priroda/*.mp3
public/assets/audio/doma/*.mp3
public/assets/audio/jidlo/*.mp3
public/assets/audio/obleceni/*.mp3
public/assets/audio/categories/*.mp3
public/assets/audio/ui/*.mp3
```

The combined set is **1,697 unique audio clips**: Farma contributes 248 (223 topic clips + intro + 24 shared UI lines), Doprava contributes 225 (224 topic clips + intro), Protiklady contributes 324 (320 topic clips + intro + 3 instruction lines), Příroda contributes 225 (224 topic clips + intro), Doma contributes 225 (224 topic clips + intro), Jídlo contributes 225 (224 topic clips + intro), and Oblečení contributes 225 (224 topic clips + intro). The 24 base UI lines are shared between topics; Protiklady adds three instruction variants. The 320 word-mode `-prompt*.mp3` clips are included. `fact` is optional in the content and asset manifests; when it is absent, the pipeline skips `-fact` and the app goes straight from the final description to the correct/reveal feedback. Topic content is version 4 and every word has a `prompt`; Protiklady also has three `promptVariants` per word, and Příroda, Doma, Jídlo, and Oblečení store `kind` and `lemma` for their mixed word types.

For a throwaway mock set, point the toolkit at a temp directory:

```bash
cd tools/assetgen
.venv/bin/assetgen all --provider mock \
  --manifest ../../public/content/zemedelske-stroje.json \
  --out ../../.tmp/mock-assets
```

Do not run the mock provider against `public/assets`: it replaces the committed speech and Recraft artwork with placeholder WAV/SVG files.

Mock TTS writes short beep WAV placeholders. The original Farma, Doprava, Příroda and Doma clips use **ElevenLabs Kristýna** on `eleven_v4`; the 832 expansion clips and the existing Protiklady/Jídlo/Oblečení clips use temporary Azure Vlasta and carry a `tbd` marker:

```dotenv
TTS_PROVIDER=elevenlabs
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=ddTFUOkzYhNsqPMyUMfA
ELEVENLABS_MODEL=eleven_v4
ELEVENLABS_OUTPUT_FORMAT=mp3_44100_128
ELEVENLABS_LANGUAGE_CODE=cs
ELEVENLABS_STABILITY=0.5
ELEVENLABS_SIMILARITY_BOOST=0.75
ELEVENLABS_USE_SPEAKER_BOOST=true
```

`ELEVENLABS_STYLE` and `ELEVENLABS_SPEED` are optional; `eleven_v4` does not support speed. The provider sends plain text (no SSML) and does not trim silence. The direct ElevenLabs API on the **free plan** rejects library voices with HTTP 402, so the Farma/Doprava set was generated through the ElevenLabs MCP; regenerating it through the API needs a paid plan or the MCP route. The **Protiklady**, **Jídlo**, **Oblečení** and all 832 expansion clips currently use Azure Vlasta because the direct API returned 402 and the MCP free tier had too few characters left. All 1,222 Azure clips are marked with a `tbd` field in the TTS manifest for later regeneration with Kristýna through the ElevenLabs MCP; see `docs/audio-todo-kristyna.md`.

Azure Vlasta remains the fallback voice:

```dotenv
TTS_PROVIDER=azure
TTS_URL=https://<resource>.cognitiveservices.azure.com/tts/cognitiveservices/v1
TTS_API_KEY=...
TTS_VOICE=cs-CZ-VlastaNeural
TTS_FORMAT=mp3
AZURE_OUTPUT_FORMAT=audio-24khz-48kbitrate-mono-mp3
TTS_RATE=+12%
TTS_PITCH=+2%
TTS_SENTENCE_SILENCE_MS=120
TTS_LEADING_SILENCE_MS=0
TTS_TRAILING_SILENCE_MS=0
TTS_TRIM_SILENCE=true
TTS_TRIM_LEADING_MS=50
TTS_TRIM_TRAILING_MS=60
TTS_TRIM_THRESHOLD_DB=-45
```

Vlasta has no Azure style/role presets. The Azure provider uses `prosody` for rate and pitch and `mstts:silence` to shorten sentence pauses. Azure pads short clips to a minimum length, so the toolkit also trims leading/trailing silence with ffmpeg after synthesis.

The only native Czech Azure voices are Vlasta (female) and Antonín (male). Some multilingual voices list Czech as a secondary locale, but they speak it with a foreign accent; Antonín is the alternative if Vlasta does not fit. For higher fidelity, set `AZURE_OUTPUT_FORMAT=audio-48khz-192kbitrate-mono-mp3` before regenerating.

Keep provider keys in `tools/assetgen/.env` only; it is git-ignored. Generate the production speech with:

```bash
cd tools/assetgen
.venv/bin/assetgen tts --provider elevenlabs \
  --voice ddTFUOkzYhNsqPMyUMfA --model eleven_v4 \
  --manifest ../../public/content/zemedelske-stroje.json \
  --force --concurrency 1
```

For the Azure fallback, use `--provider azure --voice cs-CZ-VlastaNeural` with the Azure settings above. The Azure F0 tier rate-limits around 20 requests per minute and the client honors `Retry-After`. The app reads the manifests, so file formats can change from WAV/SVG to MP3/WebP without app changes. Protiklady, Jídlo, Oblečení and the 832 expansion clips are the current Azure fallback clips. Every Azure entry carries a `tbd` field in `public/assets/audio/tts-manifest.json`; list them with `python3 -c "import json; d=json.load(open('public/assets/audio/tts-manifest.json')); print(sum(1 for i in d['items'] if i.get('tbd')))"`. Pending task: after ElevenLabs MCP credits are available (Jídlo waits for the free quota reset on 2027-01-30), regenerate every `tbd` clip with Kristýna through the MCP, update the manifest, remove the `tbd` markers, and re-verify. Do not use the direct ElevenLabs API key on the free plan.

## Docker and Portainer

The card art uses hand-inked watercolor illustration. Protiklady uses the approved clean-white botanical-lithograph style; Farma and Doprava use the earlier aged-paper encyclopedia set; Příroda uses a realistic natural-history watercolor set generated with Recraft `nano_banana_3`; Doma uses a warm home watercolor set on clean bright paper (no aged paper) generated with Recraft `nano_banana_3`; Jídlo uses a warm kitchen/food watercolor set on clean bright paper generated with Recraft `nano_banana_3`; Oblečení uses a clean bright paper contemporary clothing watercolor set generated with Recraft V4.1 raster. Images are square; a small ground or context patch is allowed, and a subtle modern manufacturer badge is allowed where appropriate. Expansion cards match each topic's existing set: Farma and Doprava use the earlier aged-paper encyclopedia style (recorded in `farma-style.json` and `doprava-style.json`), Příroda uses natural-history watercolor (`priroda-style.json`), and Protiklady keeps its clean-white lithograph style (`recraft-style.json`). The style prompt, review checklist, and retired-style notes live in `tools/assetgen/style/`; the current recipes are recorded in `tools/assetgen/style/recraft-style.json`, `farma-style.json`, `doprava-style.json`, `priroda-style.json`, `doma-style.json`, `jidlo-style.json`, and `obleceni-style.json`.

The app is a static PWA. The production container is nginx serving the Vite `dist`; there is no database and no volume.

### Local container

Use the published image:

```bash
docker compose up
```

Or build from source:

```bash
docker compose -f compose.build.yaml up --build
```

Open <http://127.0.0.1:8080>. Override the port with `SLOVICKA_PORT`.

The image is multi-stage: Node 26 builds the app, nginx serves the result. `public/assets` and `public/content` are baked into the image, so rebuild and re-pull after regenerating speech or art.

### Publish the image

Push the repository to GitHub. `.github/workflows/publish-image.yml` runs CI and publishes:

```text
ghcr.io/<owner>/slovicka:latest
ghcr.io/<owner>/slovicka:<branch>
ghcr.io/<owner>/slovicka:sha-<commit>
```

Make the GHCR package public, or add registry credentials in Portainer.

### Portainer

Create a stack from this repository with `portainer-stack.yml`, or paste the file into the Portainer web editor.

Stack variables:

| Variable | Default | Meaning |
|---|---|---|
| `SLOVICKA_IMAGE` | `ghcr.io/rplevka/slovicka:latest` | Image to deploy |
| `SLOVICKA_HOST` | `slovicka.lan` | Traefik host rule |

Prerequisites, matching the existing `kidstracker` stack:

- `slovicka.lan` resolves to the Portainer host.
- The external `traefik` network exists.
- Traefik’s default `*.lan` certificate exists.

The stack serves `https://slovicka.lan`; HTTP redirects to HTTPS. It does not create the network or certificate. It also publishes port `8082` for a direct LAN URL at `http://nas.lan:8082`; PWA install and offline mode need the HTTPS URL.

Health endpoint: `/healthz`. The image has a Docker healthcheck.

If you build on the Portainer host instead of GHCR:

```bash
docker build -t slovicka:latest .
```

Then set `SLOVICKA_IMAGE=slovicka:latest` in the stack. The image must exist on the host.

The service worker uses network-first for content and manifests and stale-while-revalidate for media, so redeploying a new image updates the game without leaving the tablet stuck on old assets.

## Structure

```
src/
  App.tsx                 screens, mode-aware audio, description ladder, feedback variants
  game/reducer.ts         pure game state machine
  game/reducer.test.ts    unit tests
  game/shuffle.ts         Fisher–Yates + seeded RNG for tests
  game/content.ts        loads content and asset manifests
  game/audio.ts           Howler-based single-channel audio
  components/             welcome, menu, intro, board, completion, quit dialog
public/
  content/                game content
  assets/                 generated speech and botanical-lithograph-style artwork
  icons/                  app icon
  manifest.webmanifest    PWA manifest
  sw.js                   offline cache
scripts/check-assets.mjs  build-time content/asset consistency check
Dockerfile                Node build + nginx runtime
nginx.conf                static serving, caching, CSP, /healthz
compose.yaml              local container build
portainer-stack.yml       Portainer/Traefik stack
.github/workflows/        CI and GHCR publishing
tools/assetgen/           Python 3.14 asset generation toolkit
docs/                     vision, word list, design doc
```

## Questions and LLM

The app uses author-written prompts, descriptions, and feedback, all generated at build time. Each word has a word-mode prompt and three description-mode clues; praise and retry phrases also have several variants. Runtime LLM generation is intentionally not in the main loop: for a 5–6-year-old it adds latency, cost, failure modes, moderation, privacy exposure, and loss of offline play.

To add variety, edit the descriptions or UI lines in `public/content/zemedelske-stroje.json`, regenerate the affected TTS clips, and rebuild. A future optional `variants` command could draft clues with an LLM for human review, but the shipped audio must remain static and reviewed.

A parent-enabled online "AI coach" can be a later experiment, not the default experience.

## Next steps

1. Child-test both modes; watch which one the child chooses and how the three descriptions land.
2. Review the generated illustrations with the child; replace any subject that is unclear at card size.
3. Decide whether 32 words in the pool with 8/10/12/16-card rounds is comfortable for the child; the 8-word 4×2 slice remains a test mode.
4. Add the remaining topics.
5. Regenerate all `tbd` Azure clips (Protiklady, Jídlo, Oblečení and expansion cards) through ElevenLabs MCP when credits are available; keep the direct API out of it.
5. Test the PWA install and offline mode on the target tablet.
