# Slovíčka — design

**Date:** 2026-11-28
**Status:** initial app implemented with generated Czech speech and encyclopedia-style artwork
**Gameplay update:** the app now supports both word-based and description-based rounds; see [`2026-12-05-dual-game-modes-design.md`](2026-12-05-dual-game-modes-design.md). Sections below describe the original description-mode baseline where they differ.
**Working title:** Slovíčka (vocabulary game)
**Product language:** Czech
**Target:** native Czech children, 5–6 years old (preschool), with basic vocabulary
**Sources:** `docs/vize.md` (product vision), `docs/words.md` (10-topic word draft), this document

## 1. Intent and why

Slovíčka is a web game that helps a native Czech child enrich their vocabulary with additional words from a range of topics. The child hears and reads a Czech description, then picks the matching picture on a board. The target word is revealed only after the answer.

The first topic is agriculture machinery, because that is the child's passion. The remaining ten topics keep the product broad and reusable for other children.

The child should be able to play independently, without an adult. The first use is for one specific child, but the product is not limited to that child.

Why now: the child is 5–6 and motivated by agriculture machinery. That interest is the wedge: a topic the child will ask to play, used to test the loop before producing content for all topics.

### 1.1 Scope of this build

This is a content-heavy product, so the work is split into milestones. The first approval covers **Milestone 1** only.

- **Milestone 1 — initial app (implemented):** the playable engine plus the full 16-word "Zemědělské stroje" topic on the final 4×4 board, with generated Czech speech and hand-inked encyclopedia-style artwork. The 8-word 4×2 slice remains a development/test mode, not the default.
- **Milestone 2 — first topic with reviewed assets:** keep the generated Czech speech and review the 16 illustrations with the child.
- **Milestone 3 — the existing 10 topics:** review the 160 draft words, produce assets, and add them to the app.
- **Full product (176 words):** Milestones 1–3 together.

The full 176-word product is a content program, not the first build. The engine is designed for 11 topics from day one, but the first approval is about proving the loop with the child.

### 1.2 Who does what

- **Builder:** code, content schema, validation pipeline, placeholder assets, technical tests, asset briefs.
- **Parent (product owner):** native-speaker review of descriptions, facts, and audio; child test sessions; final approval.
- **Child:** playtests; observations drive UX and word-difficulty changes.

The child tests are a gate, not a nice-to-have. If a child test cannot happen, the phase pauses rather than marking content approved on assumption. The parent can delegate the native review, but not the child test.

## 2. Goals

- Let a 5–6-year-old native Czech speaker play a complete category on the final 4×4 board alone.
- Enrich vocabulary with 16 words per topic; 11 topics: the existing 10 plus "Zemědělské stroje."
- Make the first topic, "Zemědělské stroje," a high-motivation vertical slice.
- Work on a tablet, offline after the first load, with no accounts, ads, or tracking.
- Keep the loop simple: hear, see, tap, gentle feedback, celebrate.

## 3. Non-goals

- No phonics, reading instruction, or letter/sound tasks.
- No score, profiles, statistics, leaderboards, or parent dashboard in the MVP.
- No runtime MCP or image generation at play time.
- No localization beyond Czech.
- No social features, chat, or external links.
- No accounts or cloud sync.

## 4. Anti-goals

- A game that feels like a test or punishes wrong answers.
- Text-heavy UI that a pre-reader cannot navigate.
- Inconsistent AI art, ambiguous images, or images that contain other answers.
- Producing 160+ assets before testing the loop with the child.
- Requiring an adult to operate the game after the first launch.
- A runtime dependency that makes the game slow, fragile, or privacy-hostile.

## 5. Target child and context

- Native Czech speaker, 5–6 years old, preschool, pre-reader.
- Knows everyday words; the goal is additional, topic-specific vocabulary.
- Loves agriculture machinery (tractors, combine harvesters, implements).
- Plays on a tablet at home, sometimes offline (car, train, grandma's house).
- A parent may help with the first launch; after that, the child plays alone.
- Attention span: 2–4 minutes. The initial app uses 16 words on a 4×4 board; the `?words=8` test mode is a quick loop check. Test whether 16 fits.

## 6. Decisions already made

- The product is a **vocabulary game**, not a phonics game.
- Keep all 10 existing topics; **append** "Zemědělské stroje" as the 11th.
- First vertical slice: "Zemědělské stroje," 8 core words. This is a temporary test build, not the final UX.
- The final board is 4×4 with 16 cards; the full topic has 16 words (8 core + 8 stretch).
- Czech only.
- Spoken description + written description; the target word stays hidden until feedback.
- Three descriptions per word: the first is the assignment, each miss advances to the next.
- Three attempts per word, then reveal; no score.
- Hand-inked, cross-hatched watercolor encyclopedia style on aged paper.
- MCP/image generation is used **offline** for asset production, not at runtime.
- Approach A: static PWA with pre-generated assets.

## 7. Approaches considered

### A. Static PWA with pre-generated assets (chosen)

Vite + React + TypeScript. Content in YAML validated by Zod. Images WebP, audio MP3/OGG. Service worker for offline. No backend. Deploy to Cloudflare Pages, GitHub Pages, or a NAS. Assets are produced offline (image-gen MCP, TTS or recorded voice), reviewed, and committed.

**Why chosen:** simplest, fastest to test, reliable, offline, private, cheap. A 5-year-old cannot break it with a tap. The MCP remains useful where it belongs: content production.

### B. Runtime MCP-generated GIFs (rejected)

The game would call an MCP server at play time to generate animations. Flexible, but latency, cost, failures, privacy, and no offline make it unsuitable for a preschool game. A child will not wait 10–30 seconds for a GIF.

### C. Native app (later)

Capacitor/Flutter. Gives an app icon, device APIs, and a kiosk feel, but adds build/release overhead and app-store review. Revisit only if the tablet has no browser or parental controls are needed.

## 8. Experience flow

### 8.1 First launch

- A welcome screen with the mascot (a friendly tractor, "Traktorík").
- One big "Začít" button; the first tap unlocks audio.
- Spoken welcome: "Ahoj! Budeme hledat obrázky. Poslechni popis a ťukni na obrázek."
- A parent can help once; the child should not need help after that.

### 8.2 Menu

- 11 category cards, each with a large icon and a short name.
- "Zemědělské stroje" first, with a tractor icon.
- Tapping a card speaks the category name and opens a category intro.
- No text-dependent navigation: icons + audio.
- A small mute button and a "Pro rodiče" link (optional, see section 15).

### 8.3 Category intro

- Large category icon, short name, one spoken sentence: "Zemědělské stroje! Najdeme stroje, které pomáhají na poli."
- Big "Hrát" button.
- Back arrow to the menu.

### 8.4 Playing

- The final board is **4×4 with 16 cards**, per the product vision.
- The first vertical slice uses the same engine with **8 cards in a 4×2 grid** (2×4 on a phone), using the 8 core words. This is a temporary test build, not the final UX.
- Board size is a configuration value; the 16-card board is the target.
- The first description plays automatically: "Je to velký stroj na velkých kolech. Jezdí po poli a pomáhá farmářům."
- The written description is shown below or above the board. The target word is not shown or spoken yet.
- A large replay button (speaker icon) is always visible.
- A progress row with one dot per word (8 in the slice, 16 in the full category); solved dots fill in.
- A home button in the corner; tap asks "Chceš skončit?" with "Ano" / "Ne, hrát dál."

### 8.5 Correct answer

1. Stop the description audio.
2. Lock and gently dim the chosen card; a short bounce/glow.
3. Reveal the target word in the feedback line: "Výborně! To je traktor."
4. Play one of five short praises: "Výborně!" / "Přesně tak!" / "Správně!" / "Skvělé!" / "Povedlo se!"
5. Play the natural correction, then one short fact: "To je traktor. Traktor tahá pluh."
6. Auto-advance after the fact audio + ~1 s; tapping anywhere skips the wait.
7. No fixed 3-second wait. No per-word GIF; the card animation and the mascot are enough.

### 8.6 Wrong answer

- Stop the description audio.
- Gentle shake; play one of four retry phrases: "Zkus to znovu." / "To není ono. Zkus to znovu." / "Ještě jednou. Poslouchej." / "Zkus jiný obrázek."
- Do not name the card the child tapped; that sounded like the answer.
- Advance to the next description for the same target. Keep the card active; the child can try again.
- Every miss counts, including tapping the same wrong card twice.
- After the third wrong attempt:
  - Say "To je ono. Tady je traktor."
  - Highlight the correct card with a soft glow.
  - Play the fact.
  - Advance after the audio + ~1 s.
- Never use a harsh buzzer or a red X.

### 8.7 Completing a round

- All cards are dimmed (8 in the vertical slice, 16 in the full category).
- Celebration: mascot cheers, confetti, short spoken praise: "Hotovo! Našli jsme 8 slov." / "Hotovo! Našli jsme 16 slov."
- Buttons: "Znovu" and "Domů."
- No "Pokračovat" screen in the final 4×4 flow. If testing shows 16 words is too long, splitting into two 8-word rounds is a fallback to evaluate, not a pre-made decision.

### 8.8 Quit, pause, and edge cases

- Home button + confirmation; pause audio on quit.
- Pause audio when the tab is hidden; resume on return.
- Ignore double taps and taps during feedback.
- Single audio channel; stop the previous clip before playing a new one.
- Preload the next description while feedback plays.
- If an asset is missing, show a neutral placeholder and log it in the build validation, not at runtime.
- If the browser blocks audio, show a "Ťukni pro zvuk" button.

### 8.9 Round assembly

The final product follows the vision: **one 4×4 board with 16 words per category, one round.** The current app already uses that, with hand-inked artwork and generated Czech audio.

The 8-word 4×2 slice remains a development/test mode (`?words=8`) for a quick loop check. It is not a separate product stage.

- If the child test shows 16 is too long for a 5–6-year-old, evaluate a two-round split. That is a fallback, not the default.
- The engine supports both board sizes; the board size is a per-category configuration value.
- The 16-word board is the target; the 8-word board is only for testing the loop with less content.

### 8.10 Progress across sessions

- No mid-round resume in the MVP. The quit confirmation prevents accidental loss; the child can replay the round.
- Persist only mute/settings. Optionally add completed-topic stars later, after the child test, if they help.
- "Znovu" starts a fresh round with a new shuffle. It does not clear any completed-topic state.

### 8.11 Descriptions and feedback

Every word has three author-written descriptions. The first is the assignment; each miss advances to the next, so the clues get more concrete without ever naming the target:

- **First wrong:** play a retry phrase and the second description. Do not name the chosen card.
- **Second wrong:** play a retry phrase and the third description.
- **Third wrong:** reveal the correct card, say "To je ono. Tady je traktor.", play the fact, then advance.
- **Every miss counts**, including tapping the same wrong card twice.
- **Feedback variety:** five praise phrases and four retry phrases, chosen at random. The audio files are generated at build time.

Runtime LLM generation is deliberately not in the app. It would add latency, cost, failure modes, moderation, privacy, and loss of offline play for a 5–6-year-old. The descriptions and feedback are static, reviewed, and generated by TTS. A future optional `variants` command could draft more clues with an LLM for human review, but the shipped game would still use pre-generated audio. A parent-enabled online "AI coach" can be a later experiment, not the main loop.

## 9. Content model

### 9.1 Structure

- 11 categories, 16 words each (176 words).
- One YAML file per category: `content/categories/<order>-<id>.yaml`.
- A build script validates with Zod and generates `manifest.json`.
- Audio and images live in `public/assets/`; content references them by path.

### 9.2 Category fields

```yaml
id: zemedelske-stroje
name: Zemědělské stroje
icon: icons/tractor.svg
order: 1
difficulty: core
intro: "Zemědělské stroje! Najdeme stroje, které pomáhají na poli."
intro_audio: audio/categories/zemedelske-stroje-intro.mp3
words: [...]
```

### 9.3 Word fields

```yaml
- id: traktor
  type: noun            # noun | verb | adjective | phrase
  lemma: traktor
  label: traktor        # revealed only after a correct answer or reveal
  descriptions:
    - "Je to velký stroj na velkých kolech. Jezdí po poli a pomáhá farmářům."
    - "Má kabinu, motor a vzadu závěs. Tahá za sebou různé nářadí."
    - "Bývá červený a na poli ho uvidíš nejčastěji. Je to stroj, který táhne ostatní nářadí."
  description_audio:
    - audio/words/traktor-desc-1.mp3
    - audio/words/traktor-desc-2.mp3
    - audio/words/traktor-desc-3.mp3
  fact: "Traktor tahá pluh."
  fact_audio: audio/words/traktor-fact.mp3
  correct: "To je traktor."
  reveal: "To je ono. Tady je traktor."
  image: images/traktor.webp
  alt: ""                # the image must not spoil the answer
  grammar:
    gender: masculine
    number: singular
    aspect: null
  difficulty: core      # core | stretch
  depictability: 5      # 1–5; 4–5 required for production
  ambiguity: none
  visual_conflicts: [pluh]   # other target words that must not appear
  review: approved      # draft | reviewed | approved
```

### 9.4 Validation rules

- 11 categories; 16 words each.
- Unique category IDs and word IDs.
- No duplicate lemma within a category.
- Every word has a non-empty `label`, 2–3 `descriptions`, `fact`, `correct`, `image`, one audio file per description, a correct audio file, and `fact_audio`.
- `reveal` is optional; when omitted, the reveal template supplies it. Use it when the label needs different grammar, for example `To jsou brány.`
- Every referenced asset exists.
- No description contains the target word or a clear inflection of it.
- Description/fact/correct audio duration < 8 s.
- Image is WebP, square or 4:3, min 512 px, max 1200 px.
- `depictability >= 4` for approved words.
- `review: approved` for shipped words.
- No duplicate `péct` across categories without an intentional note.
- A content review checklist is completed for each word (see 9.6).

### 9.5 Grammar rules

- Nouns: store gender and number. Plural-only words (*hrábě, kleště, kalhoty, řasy*) use plural agreement in the descriptions.
- Adjectives: describe a noun phrase, not a bare masculine adjective: *pohodlné křeslo*, *mokrá bunda*, *pruhované tričko*, *rozbitý hrnek*. The label is the phrase; the lemma is the adjective.
- Verbs: describe the action in a natural sentence; label the lemma, and use a natural form in the fact.
- The written description must match what the child hears. The label is the headword shown only in feedback, so the audio must not depend on the child reading it.

### 9.6 Content review checklist

For every word:

- Is it a useful next word for a native 5–6-year-old with basic vocabulary?
- Can it be shown in one clear image a child recognizes in ~1 second?
- Does the image contain another target word or visible text?
- Is each description grammatical, natural, and free of the target word?
- Does each description add a concrete clue instead of repeating the previous one?
- Is the correction grammatical after every praise variant, including plural labels?
- Is the fact short, true, and child-friendly?
- Is the audio pronunciation correct (especially *ř, ě, ch*)?
- Is the image safe, inclusive, and free of text/artifacts?
- Is the word's meaning unambiguous in this context?

### 9.7 Existing 10 topics

Keep all 10 topics. Review the words against the checklist; replace individual words only when they fail (not topics). The word list is a working draft. Known issues to review:

- Same-root/opposite pairs in one category: *hrábě/hrabat*, *přechod/přecházet*, *metr/měřit*, *uklízet/uklizený*, *oblékat/svlékat*.
- Ambiguous nouns: *zásuvka* (drawer/socket), *klika* (handle/luck), *matice* (nut/matrix), *metr* (meter/ruler), *přechod* (crossing/transition), *pošta* (post office/mail).
- Abstract adjectives: *pohodlný, uklizený, vlhký, bouřlivý, pichlavý, voňavý, odvážný, pečlivý, rušný, vzdálený*.
- Duplicate *péct* in Jídlo and Práce.
- Cross-category related words: *přechod/přecházet*, *pekař/péct*, *prodavač/nakupovat*.

## 10. First topic: Zemědělské stroje

### 10.1 Core 8 (first vertical slice)

| # | Word | First description | Fact | Notes |
|---|------|-------------------|------|-------|
| 1 | traktor | Je to velký stroj na velkých kolech. Jezdí po poli a pomáhá farmářům. | Traktor tahá pluh. | Known word; confidence builder |
| 2 | kombajn | Je to obrovský stroj, který jezdí po obilném poli. | Kombajn sklízí obilí. | High-interest |
| 3 | pluh | Je to nářadí, které se tahá po poli a obrací půdu. | Pluh obrací půdu. | Distinct shape |
| 4 | secí stroj | Je to stroj, který jezdí po poli a dává semínka do půdy. | Secí stroj seje semínka. | Stretch word |
| 5 | postřikovač | Je to stroj s velkou nádrží a dlouhým ramenem. | Postřikovač stříká vodu. | Stretch word |
| 6 | přívěs | Je to vozík, který se připojuje za velký stroj. | Přívěs veze úrodu. | Distinct from cisterna |
| 7 | nakladač | Je to stroj s velkou lžící vpředu. | Nakladač zvedá balíky. | High-interest |
| 8 | sekačka | Je to stroj, který zkracuje trávu. | Sekačka seče trávu. | Known word |

### 10.2 Stretch 8 (completes the full 4×4 category; validate with the child)

| # | Word | First description | Fact | Notes |
|---|------|-------------------|------|-------|
| 9 | válec | Je to těžký stroj, který má velký kulatý buben. | Válec rovná půdu. | Distinct roller |
| 10 | brány | Je to nářadí s mnoha hroty, které se tahá po poli. | Brány kypří půdu. | Plural-only; distinct from pluh |
| 11 | rozmetadlo | Je to stroj, který rozhazuje hnůj po poli. | Rozmetadlo rozhazuje hnůj. | Advanced; validate |
| 12 | cisterna | Je to velká nádrž na kolech. | Cisterna veze vodu. | Distinct tanker |
| 13 | sběrací vůz | Je to vůz, který sbírá trávu z pole. | Sběrací vůz sbírá trávu. | Advanced; validate |
| 14 | mulčovač | Je to stroj, který drtí trávu na malé kousky. | Mulčovač drtí trávu. | Distinct from sekačka |
| 15 | mlátička | Je to starý stroj, který zpracovává obilí. | Mlátička mlátí obilí. | Historical; validate |
| 16 | dojicí stroj | Je to stroj, který pomáhá na farmě s mlékem. | Dojicí stroj dojí krávy. | Barn machine; validate |

The stretch list is intentionally ambitious: the child loves machinery, and the goal is enrichment. Replace any word that the child does not find interesting or that cannot be shown distinctly.

### 10.3 Art notes for this topic

- Accuracy matters: a child who loves machinery will notice a wrong silhouette. Use reference photos.
- One machine per image, centered, on a simple field or farmyard background.
- No other machines or target words in the image.
- Machines are modern 2020s designs; the drawing technique is old-school, not the machinery.
- Distinct silhouettes and colors: traktor (green/yellow, John Deere-style), kombajn (green/yellow), pluh (blue), secí stroj (red), postřikovač (yellow), přívěs (green), nakladač (yellow), sekačka (red).
- A small function cue is allowed (plow with soil, combine with grain), but it must not introduce another target word.
- A subtle modern manufacturer badge is allowed where approved; no captions or random text.

## 11. Visual direction

- Hand-inked, cross-hatched illustration with soft watercolor tint on aged paper; realistic old encyclopedia plate.
- Modern 2020s machinery drawn in that old-school technique; the treatment is vintage, not the machines.
- One isolated target per machine image; a simple field or farmyard setting with a low horizon is allowed; no borders or other machines.
- Consistent fine ink hatching, muted natural palette, and three-quarter front-left camera.
- Cards: large, rounded, high contrast; target readable at 1 second.
- Mascot: a friendly tractor "Traktorík" with 4 poses (wave, cheer, think, point). Reused for welcome, praise, and celebration.
- 11 category icons: tractor, house, apple, T-shirt, tree, watering can, bus, hand, hammer, chef hat, building.
- Typography: large, rounded, Czech diacritics; no all-caps.
- Colorblind-safe: do not rely on color alone; use shape and labels.
- Reduced motion: respect `prefers-reduced-motion`; confetti and bounces can be reduced.

## 12. Audio direction

- One warm Czech voice; moderate pace; child-friendly, not robotic.
- Pre-generated files; no browser TTS at runtime.
- MVP: high-quality TTS with native-speaker review; record the first topic if the voice feels robotic.
- Assets: descriptions, facts, praise, retry, reveal, welcome, category intros, UI instructions.
- No background music; gentle SFX; mute button.
- Normalize loudness; avoid clipping; keep descriptions/facts short.
- Provide transcripts in the parent page (optional) and `alt`/text for accessibility.

## 13. Architecture

- **Stack:** Vite + React + TypeScript.
- **State:** a small state machine (`useReducer` + context) for menu → intro → playing → feedback → complete. No heavy state library.
- **Audio:** Howler.js (or a small HTMLAudio manager) with a single channel, unlock on first tap, preload the next description.
- **Content:** YAML + Zod schema; `scripts/validate-content.ts`; `scripts/build-manifest.ts`.
- **Assets:** `public/assets/images`, `public/assets/audio`; WebP + MP3/OGG.
- **PWA:** `vite-plugin-pwa`, cache-first for assets, offline fallback; installable.
- **Testing:** Vitest for pure logic (shuffle, attempts, completion, selection); Playwright smoke test optional; manual device test; child test.
- **Deployment:** static hosting (Cloudflare Pages, GitHub Pages, or NAS).
- **No backend, no analytics, no cookies.**
- **Browser targets:** iPad Safari, Android Chrome; test audio unlock and PWA install on the actual device.

### 13.1 Initial app implementation

- Vite 8 + React 19 + TypeScript.
- Game state in `src/game/reducer.ts`; pure and unit-tested with Vitest.
- `src/game/audio.ts` uses Howler with a single audio channel.
- Content at `public/content/zemedelske-stroje.json`; assets at `public/assets/`.
- 16 words on a 4×4 board; generated Czech speech and hand-inked WebP artwork.
- Service worker caches assets on first use; installable via the web app manifest.
- Commands: `npm install`, `npm run dev`, `npm test`, `npm run build`, `npm run preview`.
- Asset generation:
  ```bash
  cd tools/assetgen
  .venv/bin/assetgen all --provider mock \
    --manifest ../../public/content/zemedelske-stroje.json \
    --out ../../public/assets
  ```

## 14. Content pipeline

1. Write/update category YAML.
2. Generate images offline with an image generator (MCP or HTTP; 3 variants per word), using the shared style prompt and the approved style-reference image.
3. Review: accuracy, isolation, no text, no other target words, style consistency.
4. Optimize to WebP; resize.
5. Generate audio with TTS or record; native review.
6. Run `validate-content.ts`; fix errors.
7. Build `manifest.json`.
8. Test in the app; child test.
9. Mark words `review: approved`.

The MCP is a build-time tool, not a runtime dependency.

The starter toolkit for this pipeline lives in `tools/assetgen/`. It is a Python 3.14+ CLI (Click, Pydantic, httpx). It loads one shared style prompt, builds final prompts with per-word visual conflicts, and generates TTS, images, and animations in `mock`, `manual`, `http`, or `azure` mode. It also writes manifests and prompt sheets. See `tools/assetgen/README.md`.

## 15. Accessibility, safety, and privacy

- Touch targets ≥ 64×64 px; generous spacing.
- High contrast; colorblind-safe; text alternatives; transcripts.
- Mute; reduced motion; keyboard navigation for testing.
- No ads, accounts, tracking, external links, or personal data.
- Local storage only for settings/progress if needed.
- Parent page (optional, cheap): how to play, word list, tips, privacy statement.
- Safe imagery: no scary tools, no stereotypes, diverse people; tools shown in safe, neutral use.

## 16. Success criteria / definition of done

- A 5–6-year-old completes the 16-word 4×4 round alone, without adult help, in 2–4 minutes.
- The 8-word 4×2 test mode completes alone as a quick loop check.
- The child can replay the word and finds the button.
- Wrong answers are gentle; the reveal works; no harsh sounds.
- No audio overlap, stuck states, or double-tap bugs.
- All 8 core words have an image, description audio, fact audio, and approved content.
- The app works offline after the first load.
- Cached load time < 3 s on the target tablet.
- The child asks to play again (observed).
- The parent observes the child using at least one new word outside the game (stretch).
- No console errors; no external requests.

## 17. Risks and mitigations

| Risk | Mitigation |
|------|------------|
| Content production is the bottleneck | Mock 16 words first; child-test; then real assets and scale |
| Ambiguous images | Depictability score; isolation rule; review |
| TTS quality/pronunciation | Native review; record fallback |
| Child frustration | 3 attempts; gentle feedback; test |
| 16 words may be too long for 5–6 | Test the initial 16-word 4×4 build; fallback is two 8-word rounds |
| iPad audio autoplay | Start button gesture; Howler; device test |
| AI art inconsistency | Style guide, reference images, seeds, curation |
| Scope creep | Non-goals; phases; one topic first |
| Runtime MCP | Offline pipeline; static assets |
| Privacy | Static app; no tracking; no accounts |

## 18. Open questions / left to the builder

- Exact target tablet (iPad or Android)?
- Hosting (Cloudflare Pages, GitHub Pages, NAS)?
- Voice: TTS or recorded? Decide after hearing the first 8.
- Parent page in MVP or later?
- Category order after "Zemědělské stroje"?
- Missed-word bonus round in MVP?
- Keep all 16 words in the existing topics, or revise individual words after QA?
- Validate the stretch agriculture words with the child.
- Does 16 words on the 4×4 board fit a 5–6-year-old? Test the initial build; the fallback is two 8-word rounds or the `?words=8` test mode.

## 19. Implementation phases

1. **Phase 0 — decisions and content QA (0.5 day):** confirm tablet/hosting/voice; finalize the content checklist; review the first 16 words.
2. **Phase 1 — initial app (implemented):** Vite + React + TS; 16 words on 4×4; full loop; audio manager; replay; quit; progress; three-description ladder; varied feedback; tests. The `?words=8` mode covers the quick 4×2 loop check.
3. **Phase 2 — child test (0.5 day):** watch, note confusion, fix the top 3 issues.
4. **Phase 3 — first topic real assets (2–4 days):** art direction; 16 images; 48 descriptions + 16 facts; audio; validator; preload.
5. **Phase 4 — second child test (0.5 day):** real assets; fix.
6. **Phase 5 — scale content (1–2 weeks, parallel):** the 10 existing topics; same pipeline; native review.
7. **Phase 6 — polish and ship (2–3 days):** PWA/offline; celebration; parent page (optional); accessibility; deploy; final test.

## 20. What is left to the builder

- Choose the exact tablet, hosting, and voice.
- Build the skeleton, content schema, validator, and manifest.
- Produce and review the first topic's assets.
- Test the initial 16-word 4×4 build with the child; use `?words=8` for a quick loop check. Adjust only if 16 proves too long; feedback timing and word difficulty are also test outcomes.
- Scale content using the same pipeline.
- Keep the non-goals: no phonics, no score, no runtime MCP, no tracking.
