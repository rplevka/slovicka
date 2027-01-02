# Topic Expansions Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking this plan natively in the current worktree.

**Status:** implemented 2027-01-02 — 7 topics × 32 words, 224 images, 1,697 audio clips (1,222 Azure TBD), all checks green. Deployment task tracked below.

**Goal:** Add the 112 approved expansion cards (16 per existing topic), with matching artwork, Czech audio, manifests, docs, and live deployment.

**Architecture:** Content-only expansion on content version 4 and the existing dynamic topic loader. Keep each topic's original 16 words first, append the approved 16 words, add per-word art direction, generate WebP cards in each topic's existing visual style, synthesize temporary Azure Vlasta clips, update both manifests and docs, then merge and deploy.

**Tech Stack:** React/Vite PWA, Node validation (`scripts/check-assets.mjs`), Python 3.14 asset toolkit + PIL, Recraft MCP (`recraftv4_1_raster` / `nano_banana_3`), Azure Speech TTS via assetgen, GitHub Actions → GHCR, Portainer stack 75.

**Spec:** `docs/word-candidates/expansions.json` (approved 2027-01-01; refined through PR #18 and PR #19).

## Global Constraints

- All 7 topics grow from 16 to **32 words**; original 16 words and their order stay first.
- **112 new cards**, 3 descriptions each, existing prompts/feedback texts from the approved candidate file; no label/lemma spoilers.
- Keep each topic's current visual style:
  - Farma, Doprava: legacy hand-inked crosshatched encyclopedia watercolor on warm aged paper; `recraftv4_1_raster`.
  - Příroda: realistic natural-history watercolor on warm cream paper; `nano_banana_3`.
  - Doma, Jídlo: approved clean bright paper watercolor recipes in `tools/assetgen/style/doma-style.json` and `jidlo-style.json`; `nano_banana_3`.
  - Oblečení: approved clean bright paper clothing watercolor in `tools/assetgen/style/obleceni-style.json`; `recraftv4_1_raster`.
  - Protiklady: approved clean-white botanical lithograph style in `tools/assetgen/style/style-prompt.txt`; `recraftv4_1_raster`; paired cards share framing/reference objects.
- New images: 1024×1024 WebP, quality 86, in `public/assets/images/<topic>/<id>.webp`.
- New audio: temporary Azure `cs-CZ-VlastaNeural` via assetgen (`--no-transcripts`, concurrency 1); **every Azure entry in `tts-manifest.json` must carry a `tbd` field** naming ElevenLabs Kristýna `ddTFUOkzYhNsqPMyUMfA` (`eleven_v4`) regeneration when credits are available. Document the TODO and trace command in `docs/audio-todo-kristyna.md` and `README.md`.
- Final counts: **7 topics, 224 words, 224 images, 1697 audio, 0 problems**.
- No app UI changes unless a test proves one is required.

## Review Focus

- **Czech grammar for pluralia / plural words:** prompts and feedback must stay natural (`Kde jsou nůžky?`-style where relevant; `dveře`, `hodiny`, `troleje`, `kraťasy`, `plavky`, `boty`, `sandály`, `holínky`, `tenisky`, `brýle`, `otevřené/zavřené dveře`). Existing expansion data already covers these forms; validate again.
- **Description spoilers and cross-topic ID collisions:** run script validation before assets; IDs and image file names are global across topics.
- **Subject ambiguity in contact sheets:** reject/regenerate any card whose target cannot be named from the picture alone or that shows another topic word more prominently (`stáj` vs `ovčín`, `plot` vs `brána`, `troleje` vs `tramvaj`, `krajnice` vs `dálnice`, `chodník` vs `cyklostezka`, `mladý/starý strom`, `světlý/tmavý pokoj`).
- **Protiklady pair consistency:** paired cards must use same frame, scale, and shared reference objects; reciprocal `oppositeId` across all 32 words.
- **Manifest completeness/hash correctness:** every new image has SHA-256 file hash, 1024×1024 dimensions, correct model; every new word has prompt/desc/fact/correct/reveal audio, and all carried-over Azure clips are marked TBD for Kristýna.
- **TBD tracking:** `jq '[.items[] | select(.tbd)] | length' public/assets/audio/tts-manifest.json` must equal all Azure voice entries after generation.

---

### Task 1: Enrich expansion data with art direction and merge into content/candidates

**Files:**
- Modify: `docs/word-candidates/expansions.json`
- Modify: `docs/word-candidates/<topic>.json` (7 files)
- Modify: `public/content/<topic>.json` (7 files)
- Create: `tools/assetgen/style/farma-style.json`, `doprava-style.json`, `priroda-style.json`
- Modify: `docs/words.md`, `docs/word-candidates/roadmap.json`

**Interfaces:**
- Consumes: approved terms/descriptions from `docs/word-candidates/expansions.json`; existing content schema from `public/content/*.json`.
- Produces: 32-word content files with each new word carrying `kind`, `lemma`, `prompt`, `descriptions` (3), `fact`, `correct`, optional `reveal`, `note`, `imageIdea`, `subject`, `composition`, `visualConflicts`, `placeholderIcon`, `placeholderColor`, and Protiklady `promptVariants`/`oppositeId`/`wordType`.

- [x] **Step 1:** Write art metadata mapping for all 112 IDs (English `subject`, `composition`, `visualConflicts`; Czech `imageIdea`/`note`; placeholder icon/color).
- [x] **Step 2:** Merge approved expansions into `expansions.json` (mark `status: "approved"`, `approvedAt: "2027-01-01"`), per-topic candidate files, and production content files. Append after existing 16 words; remove/replace any prior expansion IDs so reruns stay idempotent.
- [x] **Step 3:** Validate script: 7×32 words, global unique IDs, 3 descriptions each, no label/lemma spoilers, reciprocal Protiklady pairs, `promptVariants` unique, existing 16-word prefixes unchanged. Expected: all checks pass.
- [x] **Step 4:** Record the three legacy style recipes and update word docs/roadmap; run `npm test` (45 pass) and `npm run lint`/`npm run typecheck`.
- [x] **Step 5:** Commit: `feat: add expansion word content and art direction`.

### Task 2: Generate and review 112 card images (7 topic batches)

**Files:**
- Create: `public/assets/images/<topic>/<id>.webp` (112 files)
- Create (ignored): `.art-preview/expansions/<topic>/<id>.webp`, `.art-preview/expansions/<topic>/contact-sheet.png`
- Modify: `public/assets/images/images-manifest.json`

**Interfaces:**
- Consumes: each new word's style recipe + `subject`/`composition`/`visualConflicts`.
- Produces: 112 square WebPs named by word ID and matching manifest entries with actual SHA-256.

- [x] **Step 1 (per topic, stated cost before spending):** Recraft `generate_image`, `image_size: "1:1"`, `n: 1`, model as in Global Constraints. Estimated costs: Farma 32, Doprava 32, Příroda 112, Doma 112, Jídlo 112, Oblečení 32, Protiklady 32 credits; total estimate ~464 credits. Balance was 1671 credits. Each topic batch stays below 300 credits.
- [x] **Step 2:** Download raw images, center-crop/resize to 1024×1024, save WebP q86 to production and preview paths.
- [x] **Step 3:** Build 4×4 contact sheet per topic with Czech labels; inspect all cards. Regenerate any ambiguous card singly and rebuild contact sheet.
- [x] **Step 4:** Update `images-manifest.json` with 112 new entries (sorted by id, existing 112 untouched) including file hash, provider `recraft`, model, bytes, width/height 1024. Verify all 224 files exist and hashes match.
- [x] **Step 5:** Commit: `feat: add expansion illustrations for all topics`.

### Task 3: Generate 832 expansion audio clips and mark Kristýna TBD

**Files:**
- Create: `public/assets/audio/<topic>/<id>-*.mp3` (832 clips total)
- Modify: `public/assets/audio/tts-manifest.json`
- Create: `docs/audio-todo-kristyna.md`

**Interfaces:**
- Consumes: updated `public/content/*.json`, existing assetgen Azure pipeline.
- Produces: 1697 total manifest items; every Azure item (`old` and `new`) has `tbd` marker; new clips use provider `azure`, voice `cs-CZ-VlastaNeural`, model `""`.

- [x] **Step 1:** For each topic, run assetgen TTS with `--provider azure --voice cs-CZ-VlastaNeural --only words --no-transcripts --concurrency 1`, restricted to the 16 expansion IDs, against a temp manifest or production with top-level metadata restored to `mixed`.
- [x] **Step 2:** Merge generated entries into `public/assets/audio/tts-manifest.json` preserving all 865 existing entries; update `generatedAt`.
- [x] **Step 3:** Add `tbd` to every manifest item with `provider == "azure"`:
  `"ElevenLabs Kristýna ddTFUOkzYhNsqPMyUMfA (eleven_v4) – regenerate when credits are available"`.
- [x] **Step 4:** Write `docs/audio-todo-kristyna.md` with counts by topic and filter command; verify `check:assets` audio counts and all durations > 0.4s.
- [x] **Step 5:** Commit: `feat: add expansion audio with Kristyna TBD tracking`.

### Task 4: Wire docs, run full verification, update plan/README

**Files:**
- Modify: `README.md`, `docs/words.md`, `docs/superpowers/plans/2027-01-01-expansions.md` (status/checklist)
- Possibly modify: `docs/decisions` or `DEPLOY.md` only if needed.

- [x] **Step 1:** Update all counts (32 words/topic, 224 words/images, 1697 audio), per-topic audio contributions, Azure/TBD notes, and art-style notes.
- [x] **Step 2:** Run `npm run check:assets` → expected `content check: 7 topic(s), 224 words, 224 images, 1697 audio, 0 problem(s)`.
- [x] **Step 3:** Run `npm test`, `npm run lint`, `npm run typecheck`, `npm run build`, and assetgen `pytest -q`, `ruff check`, `ruff format --check`. All pass.
- [x] **Step 4:** Commit: `docs: update expansion counts and Kristyna TBD notes`.

### Task 5: PR, CI, merge, deploy Portainer stack 75, verify live

**Files:** none.

- [ ] **Step 1:** Push branch, open PR with summary and test evidence, wait for all required checks green.
- [ ] **Step 2:** Squash-merge PR and delete branch.
- [ ] **Step 3:** Wait for publish-image workflow on `main`; redeploy Portainer stack 75 to pull `latest`.
- [ ] **Step 4:** Verify live `http://nas.lan:8082` and `https://slovicka.lan`: all 7 topics load, each has 32 words / 16 new cards drawable, images/audio HTTP 200, manifest counts 224/1697, tbd entries present, check container health.
