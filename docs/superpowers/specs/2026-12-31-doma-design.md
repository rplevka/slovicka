# Doma a domácnost — topic design

**Date:** 2026-12-31
**Status:** draft for product-owner approval
**Topic:** Doma a domácnost (internal content id `doma`)

## 1. Intent

Add **Doma a domácnost** as the fifth topic in Slovíčka. The child gets 16 everyday household words covering furniture, appliances, chores, and home qualities. The topic uses the existing two modes, 4×4 board, three-attempt ladder, and feedback loop; no new gameplay is needed.

Success: another child-focused topic with realistic, unambiguous color illustrations, ElevenLabs Kristýna audio, all static build-time assets, and the same live deployment on `slovicka.lan`.

## 2. Approved words and phrasing

The 16 words follow the approved roadmap list. Mixed kinds stay: 10 nouns, 3 verbs, 3 adjectives.

| # | id | Display label | Kind | Lemma | Prompt | Image idea |
|---|---|---|---|---|---|---|
| 1 | `pohovka` | pohovka | podstatné jméno | pohovka | Kde je pohovka? | Upholstered sofa in a living-room corner, colorful cushions, no person. |
| 2 | `koberec` | koberec | podstatné jméno | koberec | Kde je koberec? | Patterned flat rug on a wooden floor, seen slightly from above. |
| 3 | `polstar` | polštář | podstatné jméno | polštář | Kde je polštář? | Plump pillow on a plain made bed, no blanket or sofa. |
| 4 | `prikryvka` | přikrývka | podstatné jméno | přikrývka | Kde je přikrývka? | Soft folded/draped quilt on a bed, no pillow or sofa. |
| 5 | `skrin` | skříň | podstatné jméno | skříň | Kde je skříň? | Tall contemporary wardrobe/cupboard with doors, room corner. |
| 6 | `zasuvka` | zásuvka | podstatné jméno | zásuvka | Kde je zásuvka? | Open wooden drawer pulled out of a dresser; explicitly not an electrical socket. |
| 7 | `klika` | klika | podstatné jméno | klika | Kde je klika? | Close-up of a door handle on a closed door. |
| 8 | `zaclona` | záclona | podstatné jméno | záclona | Kde je záclona? | Light sheer white lace curtain hanging at a bright window; not a heavy drape. |
| 9 | `vysavac` | vysavač | podstatné jméno | vysavač | Kde je vysavač? | Canister or upright vacuum cleaner alone on the floor, no person. |
| 10 | `pracka` | pračka | podstatné jméno | pračka | Kde je pračka? | Front-loading washing machine in a bathroom/laundry corner. |
| 11 | `zametat` | zametat | sloveso | zametat | Kde se zametá? | Child or adult sweeping crumbs/dust with a broom and dustpan; no toy-box tidying. |
| 12 | `uklizet` | uklízet | sloveso | uklízet | Kde se uklízí? | Child putting toys/books into a box or wiping a shelf; no broom. |
| 13 | `odpocivat` | odpočívat | sloveso | odpočívat | Kde se odpočívá? | Child resting calmly on a plain bed with eyes closed or a relaxed pose; avoid visible pillow/blanket/sofa props. |
| 14 | `pohodlny` | pohodlné křeslo | přídavné jméno | pohodlný | Kde je pohodlné křeslo? | Deep plush armchair with thick cushions, clearly softer and more inviting than a plain sofa; no person. |
| 15 | `uklizeny` | uklizený pokoj | přídavné jméno | uklizený | Kde je uklizený pokoj? | Neat child's room with toys put away, tidy bed, books aligned; no action figure sweeping. |
| 16 | `rozbity` | rozbitý hrneček | přídavné jméno | rozbitý | Kde je rozbitý hrneček? | Broken ceramic mug with a clear crack and a few shards on a table/floor. |

**Phrasing decision:** the three bare adjectives from the roadmap are displayed as concrete adjective+noun phrases, matching Příroda's `mokrá tráva` / `studený sníh` pattern. The `lemma` field keeps the approved base adjective. This makes each card visually and grammatically concrete. Verbs stay as the approved infinitives and use natural Czech questions in `prompt`.

Each word ships with 3 Czech descriptions (no label/lemma spoilers), one `prompt`, one `fact`, one `correct` line, and an optional custom `reveal` where the default template sounds awkward.

## 3. Topic copy and metadata

- **Menu name:** `Doma a domácnost`
- **Menu hint:** `Nábytek, domácí spotřebiče a domácí práce.`
- **Menu icon:** `🏠`
- **Content category id:** `doma`
- **Content category icon:** `home`
- **Intro:** `Doma! Najdeme věci, které máme v pokoji a v kuchyni.`

## 4. Visual style

**Approach chosen: warm realistic home watercolor on clean paper.**

- Realistic, colorful contemporary household objects and small home moments, in the same painterly watercolor family as Příroda.
- **Clean bright paper/background** — explicitly **no aged paper**, no cream/yellow cast, no stains, no torn edges, no sepia, no border frame. Warmth comes from the furniture, wood, textiles, and soft interior light, not from yellowing the paper.
- Square 1024×1024 WebP, centered complete subject at roughly 70% of the frame, generous clean margin.
- A small context patch is allowed (floorboards, wall corner, window edge) when it helps the object read. One target per image; avoid props that are another topic word.
- No text, numbers, logos, watermarks, captions, or icons.
- Characters (for verbs): friendly, natural, contemporary clothes, diverse; action must read at card size.
- Visual-conflict matrix and image briefs live in `docs/word-candidates/doma.json`.

**Why this over the alternatives:**

- *Clean white-ground botanical lithograph* (Protiklady style): very legible, but clinical and colder; there is no botanical/historical reason for it here.
- *Full cozy room scenes*: richer context, but busy 4×4 cards and high risk of confusing furniture words with each other.
- *Aged-paper natural-history watercolor*: rejected by the product owner for this topic; keep paper clean.

**Generation route:** ElevenLabs Creative image generation with Gemini Nano Banana 3, 1:1 / 1K. No existing card is used as a visual reference; the prose above is authoritative, because the Příroda cards carry the aged-paper treatment that is explicitly excluded here.

**Sample and batch gate:** generate one sample card (`pohovka`) first and get product-owner approval in chat for the look. Then generate the remaining 15 cards and review all 16 on a contact sheet; regenerate rejects one at a time. Estimate credits with `estimate_only` before each batch, report the cost in chat, and generate only after the product owner agrees.

## 5. Audio

- Voice: ElevenLabs **Kristýna** (`ddTFUOkzYhNsqPMyUMfA`), model `eleven_v4`, Czech, MP3 44.1 kHz/128 kbps, same settings as Příroda.
- Generate through the ElevenLabs MCP route where needed; do not switch to Azure and do not use the direct API key if it returns `402 paid_plan_required`.
- Per word: 7 clips = `-prompt`, `-desc-1`…`-desc-3`, `-correct`, `-reveal`, `-fact` = 112 clips.
- Category intro clip: `public/assets/audio/categories/doma-intro.mp3` = 1 clip.
- Total new audio: **113 clips**; combined manifest grows from 526 to **639**.
- Files live in `public/assets/audio/doma/` with matching manifest entries and a transcript (`text`) per clip. No new shared UI lines.

## 6. Artifacts and wiring

- `docs/word-candidates/doma.json` — full candidate record with words, texts, image briefs, visual conflicts.
- `public/content/doma.json` — version 4 content file using the existing schema.
- `public/content/topics.json` — append the fifth topic entry.
- `public/assets/images/doma/*.webp` — 16 images; add 16 entries to `public/assets/images/images-manifest.json` with matching SHA-256 hash, bytes, and dimensions (64 → **80** images).
- `public/assets/audio/doma/*.mp3` + `public/assets/audio/categories/doma-intro.mp3` — 113 files; add entries to `public/assets/audio/tts-manifest.json` (526 → **639** items).
- `docs/words.md` — mark Doma with final status and reflect the concrete adjective phrasing.
- `docs/word-candidates/roadmap.json` — update Doma to `words-approved`.
- `README.md` — update topic count, word/image/audio counts, and note the Doma visual style and voice.
- Record the Doma style recipe in `tools/assetgen/style/` (or the existing style documentation) without overwriting the approved Protiklady/Příroda notes.

No app code change is expected: content version 4 already supports mixed kinds, phrase labels, custom prompts, dynamic topics, hash-busted image URLs, and solved-card labels. If a real bug appears, fix it separately with tests.

## 7. Verification and delivery

- `npm run check:assets`: **5 topics, 80 words, 80 images, 639 audio, 0 problems**.
- `npm test`: all web tests pass (currently 32).
- `npx tsc --noEmit` and `npm run build` pass.
- Python `tools/assetgen` tests pass if that toolkit is touched.
- Contact sheet and Czech texts reviewed by the product owner in chat before the TTS batch and deploy; fix flagged items first. All approvals and spending confirmations happen in this chat with the product owner; there is no separate approval channel or pre-set credit ceiling.
- Commit and push to `main`; wait for the GitHub Actions CI/publish image workflow to succeed.
- Redeploy Portainer stack 75 from the new commit; verify config hash and healthy container.
- Verify live at `http://nas.lan:8082` and `https://slovicka.lan`: topic in menu, 16 cards in both modes, Doma intro + word prompt/description audio 200, all 16 images 200, solved-card label works.

## 8. Non-goals

- No new gameplay mode, scoring, timer, or UI redesign.
- No changes to existing topics or regeneration of existing art/audio.
- No runtime LLM, MCP, TTS, or image generation.
- No new shared UI lines.
- No CI/supply-chain hardening in this topic change.
- No aged-paper background, sepia, or muted palette for Doma.

## 9. Reviews and tradeoffs

- **Checkpoints:** one style sample (`pohovka`) is approved in chat before the 15-image batch; then the candidate texts and 16-image contact sheet are approved before generating all 113 audio clips.
- **Image ambiguity:** `zásuvka` = drawer, `záclona` = sheer curtain, `pohodlné křeslo` = armchair (not the `pohovka`), `uklízet` vs `uklizený pokoj` = action vs result. Prompts and descriptions must keep these contrasts explicit.
- **Cost:** 16 image generations are the expensive part; run `estimate_only`, report the credits in chat, and get the product owner's go-ahead before generating.
