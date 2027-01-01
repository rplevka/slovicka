# Jídlo a vaření — topic design

**Date:** 2027-01-01
**Status:** approved by product owner 2027-01-01
**Topic:** Jídlo a vaření (internal content id `jidlo`)

## 1. Intent

Add **Jídlo a vaření** as the sixth topic in Slovíčka. The child learns 16 food, kitchen-tool, cooking-action, and taste words through the existing two modes and 4×4 board. No new gameplay is needed.

Selected direction: keep **vaření** (cooking), not a drinks-focused topic. The word list adds the cooking verbs `vařit` and `smažit`, keeps `péct`, and keeps the food/tool core. `míchat` and `loupat` are dropped to keep 16 words.

## 2. Proposed 16 words

| # | id | Display label | Kind | Lemma | Prompt | Image idea |
|---|---|---|---|---|---|---|
| 1 | `mrkev` | mrkev | podstatné jméno | mrkev | Kde je mrkev? | Fresh orange carrots with green tops, one bunch, clean surface. |
| 2 | `paprika` | paprika | podstatné jméno | paprika | Kde je paprika? | Whole red and yellow bell peppers (paprika), not ground spice. |
| 3 | `jahoda` | jahoda | podstatné jméno | jahoda | Kde je jahoda? | Ripe red strawberries with green leaves, close-up. |
| 4 | `boruvka` | borůvka | podstatné jméno | borůvka | Kde je borůvka? | Dark blue blueberries with a few green leaves, close-up. |
| 5 | `rohlik` | rohlík | podstatné jméno | rohlík | Kde je rohlík? | Czech crescent-shaped bread roll, golden crust, plain surface. |
| 6 | `syr` | sýr | podstatné jméno | sýr | Kde je sýr? | Wedge of yellow cheese with holes, plain board. |
| 7 | `jogurt` | jogurt | podstatné jméno | jogurt | Kde je jogurt? | Open cup of white yogurt with a spoon, no fruit pieces. |
| 8 | `polevka` | polévka | podstatné jméno | polévka | Kde je polévka? | Bowl of warm vegetable soup with spoon and light steam, no cooking pot. |
| 9 | `panev` | pánev | podstatné jméno | pánev | Kde je pánev? | Clean empty frying pan on a neutral kitchen surface, no food. |
| 10 | `varecka` | vařečka | podstatné jméno | vařečka | Kde je vařečka? | Wooden cooking spoon on a clean kitchen surface, no bowl. |
| 11 | `varit` | vařit | sloveso | vařit | Kde se vaří? | Pot of water boiling on a stove with bubbles and steam, no soup bowl. |
| 12 | `smazit` | smažit | sloveso | smažit | Kde se smaží? | Food sizzling in a frying pan on a stove, spatula in action, clear frying action. |
| 13 | `pect` | péct | sloveso | péct | Kde se peče? | Baking tray with bread or cookies in an oven, warm oven light, clear baking scene. |
| 14 | `krajet` | krájet | sloveso | krájet | Kde se krájí? | Knife cutting a carrot/cucumber on a wooden cutting board, clear slicing action. |
| 15 | `sladky` | sladký med | přídavné jméno | sladký | Kde je sladký med? | Honey jar with a wooden dipper and dripping honey, no bread. |
| 16 | `kysely` | kyselý citron | přídavné jméno | kyselý | Kde je kyselý citron? | Whole lemon with a cut slice showing juicy sour flesh. |

**Phrasing decision:** matching Doma's `pohodlné křeslo` / `uklizený pokoj` pattern, the two bare adjectives become concrete adjective+noun labels (`sladký med`, `kyselý citron`); `lemma` keeps `sladký` / `kyselý`. Verbs use natural questions (`Kde se vaří?`, `Kde se smaží?`, etc.) and custom feedback.

Each word gets 3 Czech descriptions without label/lemma spoilers, one fact, one correct line, and the shared negative reveal template (`Ne, hledali jsme jiný obrázek. Tady je {{label}}.`).

## 3. Topic copy and metadata

- **Menu name:** `Jídlo a vaření`
- **Menu hint:** `Potraviny, kuchyňské náčiní a vaření.`
- **Menu icon:** `🍳`
- **Content category id:** `jidlo`
- **Content category icon:** `food`
- **Intro:** `Jídlo! Co dobrého uvaříme?`
- **Menu sample image:** `polevka` (first sample generated/reviewed; can switch to another food card if it reads better in the grid).

## 4. Visual style

Reuse the approved **clean-paper warm home watercolor** family from Doma (`tools/assetgen/style/doma-style.json`): realistic, colorful contemporary kitchen/food subjects, soft painterly washes, clean bright white paper, no aged paper/sepia/stains/frame/text. Square 1024×1024 WebP, subject ~70% of frame, small kitchen/table context patch allowed. One target per image; avoid cross-word props (empty pan for `pánev` vs food frying for `smažit`; bowl of soup for `polévka` vs boiling pot for `vařit`; no pot in `polévka`, no bowl in `vařečka`).

Generation: **Recraft `generate_image`**, model `nano_banana_3`, `image_size: 1:1`, `n: 1`, using a new `tools/assetgen/style/jidlo-style.json` derived from the approved Doma clean-paper style with kitchen/food notes. Current Recraft balance is 1854 credits; 16 images at 7 credits ≈ 112 credits plus any regenerations. Generate one sample (`polévka`) first, approve it in chat, then the remaining 15 and review a contact sheet.

## 5. Audio — current quota constraint

Voice requirement remains ElevenLabs **Kristýna** (`ddTFUOkzYhNsqPMyUMfA`, `eleven_v4`), never Azure. 113 new clips = 16 words × 7 (`-prompt`, 3 descriptions, `-correct`, `-reveal`, `-fact`) + `jidlo-intro`; total audio grows from 639 to **752**.

**Blocking quota:** the ElevenLabs workspace is on the free tier with `10,000` characters/month; `9,134` are already used, leaving only **866 characters** with reset on **2027-01-30 09:36 UTC**. The full Jídlo script needs roughly 4,000 characters, so all 113 Kristýna clips cannot be generated now without an upgrade or waiting for the reset.

Proposed phased delivery:
1. Draft words/content + generate/review 16 Recraft cards now (images do not depend on the voice quota).
2. Generate the 113 Kristýna clips after the quota resets or after the product owner upgrades/decides another voice route; then wire the topic into the app, verify, and deploy.
3. Do not ship a half-audio topic; do not silently switch to Azure.

**Update 2027-01-01 (product-owner decision):** temp audio for Jídlo is generated now with the existing Azure **Vlasta** fallback TTS pipeline so the topic can be wired and verified. Keep a pending task to regenerate all 113 Jídlo clips with ElevenLabs **Kristýna** (`eleven_v4`) through the MCP after the free quota resets on 2027-01-30 (or earlier if credits become available), update the manifest/text metadata, and re-verify. Do not ship half-audio; this Azure fallback is temporary and explicit.

## 6. Artifacts and wiring (once audio is available)

- `docs/word-candidates/jidlo.json` and `public/content/jidlo.json` (version 4, copied 24-line UI array).
- `public/assets/images/jidlo/*.webp` (16) and 16 new entries in `images-manifest.json` (80 → 96).
- `public/assets/audio/jidlo/*.mp3` (112) + `public/assets/audio/categories/jidlo-intro.mp3`; 113 new entries in `tts-manifest.json` (639 → 752).
- `public/content/topics.json` sixth topic entry with `sampleImage: "polevka"`.
- `docs/words.md`, `docs/word-candidates/roadmap.json`, `README.md`, and `tools/assetgen/style/jidlo-style.json`.
- No app-code changes expected; `check:assets` must report 6 topics, 96 words, 96 images, 752 audio, 0 problems.

## 7. Verification

- `npm run check:assets`, `npm test`, `npx tsc --noEmit`, `npm run build`, Python assetgen tests.
- Contact sheet + Czech texts approved in chat before audio.
- Live deploy via GitHub Actions → GHCR → Portainer stack 75; verify topic, 16 cards, both modes, sample images, reveal behavior, audio 200; current Doma tests remain green.

## 8. Non-goals

- No drinks-focused topic rename, no new gameplay, no app redesign, no Azure voice fallback, no runtime TTS/image generation, no changes to existing topics' assets.

## 9. Resolved product-owner decisions (2027-01-01)

1. **Word list approved as proposed**, including swapping `míchat`/`loupat` for `vařit`/`smažit` and using `sladký med`/`kyselý citron`.
2. **Phased delivery approved:** draft words/content and produce/review the 16 Recraft images now. Generate the 113 ElevenLabs Kristýna clips after the free-tier reset on 2027-01-30 (or earlier if quota becomes available); no Azure fallback, no paid upgrade, no half-audio deploy. Finish wiring, verification, and deployment only after audio exists.
