# Dual Game Modes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the player choose word-based or description-based guessing on the category intro, and keep both modes working for Farma and Doprava.

**Architecture:** Add a `GameMode` value to the reducer, branch the prompt/audio/UI by mode, and add a required `prompt` field and `-prompt` audio asset to every word. The existing description ladder, feedback, next-round phrases, and reveal stay unchanged.

**Tech Stack:** React 19 + TypeScript, Vitest, Python assetgen with ElevenLabs, Node build-time asset checks.

**Spec:** `docs/superpowers/specs/2026-12-05-dual-game-modes-design.md`

## Global Constraints

- Czech only; native 5–6-year-old audience.
- Farma and Doprava a cestování both have 16 words.
- Description mode must never show or speak the target word before feedback.
- Word mode must show the target label and play a spoken prompt.
- Three attempts per word; no score or timer.
- Static build-time assets only.
- Content version becomes 4.
- All 32 prompts must be generated with the current ElevenLabs voice `ddTFUOkzYhNsqPMyUMfA`, model `eleven_v4`.
- The mode choice is per round; `Znovu` repeats it and `Domů` asks again.

## Review Focus

- A word-mode miss must keep the same prompt and must not advance `descriptionIndex`.
- A description-mode miss must advance exactly one clue and clamp at the last clue.
- Switching topics or returning home must reset the mode to `null`.
- The intro with two mode cards must fit a tablet and a phone without covering controls.
- A missing prompt asset must fail `npm run build`, not appear as silence at runtime.

---

### Task 1: Reducer mode state

**Files:**
- Modify: `src/game/reducer.ts`
- Test: `src/game/reducer.test.ts`

**Interfaces:**
- Produces: `export type GameMode = 'word' | 'description'`
- Produces: `GameState.mode: GameMode | null`
- Produces: `GameAction` `BEGIN_ROUND` with `{ mode: GameMode }`
- Produces: `beginRound(state: GameState, mode: GameMode): GameState`

- [ ] **Step 1: Write failing reducer tests**

Add tests that:
- `BEGIN_ROUND` with `mode: 'word'` sets `state.mode === 'word'`.
- A wrong answer in word mode leaves `descriptionIndex === 0`.
- A wrong answer in description mode still advances to 1, then 2, then clamps.
- `RESTART` preserves the mode.
- `GO_MENU` and `OPEN_CATEGORY` set `mode` to `null`.

Update the existing `beginRound()` test helper to pass `mode: 'description'`.

Run: `npm test -- src/game/reducer.test.ts`
Expected: FAIL because `mode` is not in state and `BEGIN_ROUND` does not accept a mode.

- [ ] **Step 2: Implement the mode state**

In `src/game/reducer.ts`:
- Add `GameMode` and `mode` to `GameState`.
- Add `mode` to `createInitialState`, `GO_MENU`, `LOAD_WORDS`, and `OPEN_CATEGORY`.
- Change `BEGIN_ROUND` to `{ type: 'BEGIN_ROUND'; mode: GameMode }`.
- Change `beginRound(state, mode)` to set `mode`.
- `RESTART` uses `state.mode ?? 'description'`.
- `selectWord` advances `descriptionIndex` only when `state.mode === 'description'`; otherwise keep it at 0.
- `advance` preserves mode.

Run: `npm test -- src/game/reducer.test.ts`
Expected: PASS.

- [ ] **Step 3: Commit**

```bash
git add src/game/reducer.ts src/game/reducer.test.ts
git commit -m "feat: add word and description game modes"
```

### Task 2: Content prompt contract

**Files:**
- Modify: `src/game/types.ts`
- Modify: `src/game/content.ts`
- Modify: `src/game/content.test.ts`
- Modify: `scripts/check-assets.mjs`
- Modify: `tools/assetgen/assetgen/manifest.py`
- Modify: `tools/assetgen/assetgen/commands/common.py`
- Modify: `public/content/zemedelske-stroje.json`
- Modify: `public/content/doprava.json`
- Modify: `tools/assetgen/tests/test_manifest.py`

**Interfaces:**
- Consumes: none.
- Produces: `Word.prompt?: string`
- Produces: `-prompt` audio item text for every app word.
- Produces: content version 4 and `SUPPORTED_CONTENT_VERSION = 4`.

- [ ] **Step 1: Write the failing content tests**

In `src/game/content.test.ts`:
- Set the valid fixture to version 4.
- Add `prompt: 'Kde je traktor?'` to the fixture word.
- Add a test that a word without `prompt` throws `/nemá slovní zadání/`.
- Keep the old-version test at version 3.

In `tools/assetgen/tests/test_manifest.py`:
- Add a test that a word without `prompt` still loads (the asset toolkit treats prompt as optional for the example manifest), and a test that a word with `prompt` keeps it.
- If the app contract requires prompt, enforce it in `assertSupportedContent`, not in the generic manifest model.

Run: `npm test -- src/game/content.test.ts` and the Python manifest tests.
Expected: FAIL because content version 4 and prompt validation do not exist.

- [ ] **Step 2: Add prompt fields to both topic files**

Use these exact prompts for Farma:

```
traktor: Kde je traktor?
kombajn: Kde je kombajn?
pluh: Kde je pluh?
seci-stroj: Kde je secí stroj?
postrikovac: Kde je postřikovač?
prives: Kde je přívěs?
nakladac: Kde je nakladač?
sekacka: Kde je sekačka?
cisterna: Kde je cisterna?
balikac: Kde je balíkovač?
stodola: Kde je stodola?
silo: Kde je silo?
kravin: Kde je kravín?
obili: Kde je obilí?
seminko: Kde je semínko?
kurnik: Kde je kurník?
```

Use these exact prompts for Doprava:

```
autobus: Kde je autobus?
tramvaj: Kde je tramvaj?
lokomotiva: Kde je lokomotiva?
letadlo: Kde je letadlo?
vrtulnik: Kde je vrtulník?
lod: Kde je loď?
kolobezka: Kde je koloběžka?
jizdni-kolo: Kde je jízdní kolo?
semafor: Kde je semafor?
prechod: Kde je přechod?
zastavka: Kde je zastávka?
nadrazi: Kde je nádraží?
letiste: Kde je letiště?
kufr: Kde je kufr?
volant: Kde je volant?
helma: Kde je helma?
```

Set `"version": 4` in both files.

- [ ] **Step 3: Implement the contract**

- `Word` in `types.ts`: add `prompt?: string`.
- `assertSupportedContent` in `content.ts`: version 4; require a non-empty `prompt` for every word; throw `Slovo ${id} nemá slovní zadání.`
- `manifest.py`: add `prompt: str | None = None`.
- `common.py`: when `word.prompt` is present, append an `AssetItem` with id `${word.id}-prompt`, file `${word.id}-prompt`, text `word.prompt`.
- `check-assets.mjs`: `SUPPORTED_CONTENT_VERSION = 4`; require a prompt and add `${word.id}-prompt` to expected audio.
- Both content files: add `prompt` per word and bump version.

Run: `npm run check:assets` and `cd tools/assetgen && .venv/bin/python -m pytest -q`.
Expected: `check:assets` reports the missing prompt audio; Python tests PASS.

- [ ] **Step 4: Commit**

```bash
git add src/game/types.ts src/game/content.ts src/game/content.test.ts scripts/check-assets.mjs tools/assetgen public/content
git commit -m "feat: add word-mode prompts to topic content"
```

### Task 3: Mode choice and prompt UI

**Files:**
- Modify: `src/components/CategoryIntro.tsx`
- Modify: `src/components/GameScreen.tsx`
- Modify: `src/components/WelcomeScreen.tsx`
- Modify: `src/App.tsx`
- Modify: `src/App.test.tsx`
- Modify: `src/styles.css`
- Modify: `public/content/zemedelske-stroje.json` (welcome UI line)
- Modify: `public/content/doprava.json` (welcome UI line)

**Interfaces:**
- Consumes: `GameMode`, `GameState.mode`, `Word.prompt`, `-prompt` audio.
- Produces: `CategoryIntro.onPlay: (mode: GameMode) => void`
- Produces: `activePromptUrl(state, content): string | undefined`

- [ ] **Step 1: Write failing UI tests**

In `src/App.test.tsx`:
- Add `prompt` to each mock word.
- Add `-prompt.mp3` URLs to the audio map.
- Change `startGame(mode: 'word' | 'description' = 'description')` to click `Podle popisu` or `Podle slova`.
- Keep the description-mode tests.
- Add a word-mode test: after `startGame('word')`, the prompt panel shows `word X` (not `Popis X.`), and `audio.play` receives `word-X-prompt.mp3`.
- Add a test that word mode and description mode buttons are both present on the intro.

Run: `npm test -- src/App.test.tsx`
Expected: FAIL because the intro still has one `Hrát` button and no word-mode prompt logic.

- [ ] **Step 2: Implement the intro choice**

`CategoryIntro.tsx`:
- Import `GameMode`.
- Change `onPlay` to `(mode: GameMode) => void`.
- Replace the single primary button with two mode cards:
  - `Podle slova`, hint `Uslyšíš slovo.`, icon `📖`, calls `onPlay('word')`.
  - `Podle popisu`, hint `Uslyšíš nápovědu.`, icon `💡`, calls `onPlay('description')`.

`App.tsx`:
- Import `GameMode` and `GameState`.
- `play(mode: GameMode)` dispatches `{ type: 'BEGIN_ROUND', mode }`.
- Add `activePromptUrl(state, content)`:
  - `null` if no active word;
  - `${id}-prompt` when `state.mode === 'word'`;
  - `${id}-desc-${descriptionIndex + 1}` otherwise.
- Use it in the playing effect, replay, and cancelQuit.
- In the wrong effect, if `state.mode === 'word' && state.attempts === 2`, append `${activeId}-fact` after the retry phrase. Never add the wrong card's audio.

`GameScreen.tsx`:
- In word mode show `activeWord.label` in a large `prompt-word` element; otherwise show the current description.
- Use `Přehrát slovo` / `Přehrát popis` for the replay labels.

`WelcomeScreen.tsx`:
- Subtitle becomes `Poslechni zadání a ťukni na obrázek.`

`styles.css`:
- Add `.mode-choice`, `.mode-question`, `.mode-buttons`, `.mode-button`, `.mode-icon`, `.mode-name`, `.mode-hint`.
- Two columns on wide screens, one column below 560 px.
- Add `.prompt-word` with the old large word styling.

Both topic files:
- Change `ui-welcome` to `Ahoj! Budeme hledat obrázky. Poslechni zadání a ťukni na obrázek.`

- [ ] **Step 3: Run tests**

Run: `npm test`
Expected: PASS (all reducer, content, and app tests).

- [ ] **Step 4: Commit**

```bash
git add src public/content
git commit -m "feat: choose word or description mode before a round"
```

### Task 4: Generate prompt audio and verify the build

**Files:**
- Modify: `public/assets/audio/**`
- Modify: `public/assets/audio/tts-manifest.json`

- [ ] **Step 1: Generate the 32 word prompts with ElevenLabs**

Use `--provider elevenlabs` explicitly. Run one topic at a time with `--ids` for every word, without `--force`, so existing clips are skipped and only missing prompts are generated:

```bash
cd tools/assetgen
.venv/bin/assetgen tts --provider elevenlabs --manifest ../../public/content/zemedelske-stroje.json \
  --ids traktor,kombajn,pluh,seci-stroj,postrikovac,prives,nakladac,sekacka,cisterna,balikac,stodola,silo,kravin,obili,seminko,kurnik \
  --concurrency 2
.venv/bin/assetgen tts --provider elevenlabs --manifest ../../public/content/doprava.json \
  --ids autobus,tramvaj,lokomotiva,letadlo,vrtulnik,lod,kolobezka,jizdni-kolo,semafor,prechod,zastavka,nadrazi,letiste,kufr,volant,helma \
  --concurrency 2
```

- [ ] **Step 2: Regenerate the shared welcome clip**

Because the welcome text changed in both topic files, regenerate `ui-welcome` once:

```bash
.venv/bin/assetgen tts --provider elevenlabs --manifest ../../public/content/zemedelske-stroje.json \
  --ids ui-welcome --concurrency 1
```

- [ ] **Step 3: Verify assets**

Run: `cd /workspace/slovicka && npm run check:assets`
Expected: `2 topic(s), 32 words, 32 images, 249 audio, 0 problem(s)` (or the exact count after generation, with zero problems).

Run: `npm test`, `npx tsc --noEmit`, `npm run build`.
Expected: all pass; `dist` includes every `-prompt.mp3`.

- [ ] **Step 4: Commit**

```bash
git add public/assets/audio
git commit -m "feat: add spoken word-mode prompts"
```

### Task 5: Documentation and release verification

**Files:**
- Modify: `README.md`
- Modify: `docs/superpowers/specs/2026-11-28-slovicka-design.md`
- Modify: `docs/vize.md`
- Modify: `tools/assetgen/README.md`

- [ ] **Step 1: Update the docs**

Describe:
- two modes and where the choice lives;
- word mode shows the target and plays `Kde je …?`;
- word mode plays the fact after the second miss;
- description mode keeps the clue ladder;
- content version 4 and the required `prompt` field;
- the asset count and the `-prompt` audio naming;
- the neutral welcome line.

- [ ] **Step 2: Final checks**

Run:

```bash
npm run check:assets
npm test
npx tsc --noEmit
npm run build
cd tools/assetgen && .venv/bin/ruff check assetgen tests && .venv/bin/ruff format --check assetgen tests && .venv/bin/python -m pytest -q
```

Expected: all pass.

- [ ] **Step 3: Commit and deploy**

Commit the docs and any final fixes, push `main`, wait for the publish-image workflow, then redeploy Portainer stack 75 and verify:
- both mode buttons render;
- word mode shows and plays the target word;
- description mode still hides the target;
- a word-mode miss keeps the clue and does not name the wrong card;
- `/assets/audio/zemedelske-stroje/traktor-prompt.mp3` returns 200.

## Self-Review

- The spec's two modes, choice point, per-round reset, word-mode fact hint, prompt schema, welcome line, and both topics are covered by Tasks 1–5.
- The reducer and UI tests cover mode reset, word-mode no clue advance, description-mode clue advance, neutral card labels, and both intro buttons.
- The asset check covers missing prompt text and missing prompt audio.
- The plan avoids changing the next-round phrase and completion behavior.
