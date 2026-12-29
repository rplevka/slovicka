# Protiklady (adjective topic) plan

**Status:** implemented 2026-12-28. All 16 illustrations regenerated on 2026-12-29 in the approved clean-white, medium-ink botanical-lithograph style; `kratky-had` regenerated the same day so the short snake is clearly shorter on a long branch. **164 Protiklady audio clips** generated with Azure Vlasta as a temporary fallback, including four prompt phrasings per word and three description-mode instructions. All 48 descriptions were rewritten on 2026-12-29 so every clue states the cue card's property instead of only naming the object, and 44 changed clips were regenerated. **TODO:** regenerate all 164 Protiklady clips with ElevenLabs Kristýna via the ElevenLabs MCP after the free quota resets on 2026-12-30 21:28 UTC (needs ~6,800 characters); do not use the direct ElevenLabs API.
**Candidate source:** `docs/word-candidates/protiklady.json`
**Review page:** `words.html` in the art-preview gallery (`http://nas.lan:8090/words.html`)

## Goal

Add a 16-card **Protiklady** topic made from 8 opposite adjective pairs. Each card targets an adjective in a concrete Czech phrase, for example `velký slon` / `malý slon`.

## Decisions

- Use phrase labels, not bare adjectives: `velký slon`, not `velký`. This avoids Czech gender agreement breaking the game.
- Store the bare adjective as `lemma` and the phrase as `label`.
- Keep both existing modes, but the task is opposite-finding: the prompt names or describes the **cue** card; the child taps its **opposite**. Both cards stay on the board.
- `Podle slova` prompts with the cue in the dative: “Najdi protiklad ke smutnému chlapci.” for target `veselý kluk`. Each word has three alternates (`promptVariants`) so the request cycles through four structures: `Najdi protiklad k…`, `Který obrázek je opakem…?`, `Ukaž mi opačný obrázek k…`, and `Co je protikladem…?`.
- `Podle popisu` describes the cue card, preceded by one of three rotating instructions: `Najdi protiklad.`, `Najdi opak.`, or `Ukaž opačný obrázek.` The child taps the opposite card. Every clue must state the cue card's differentiating property, not just its noun, so a description cannot fit both cards in the pair.
- Descriptions must not contain the phrase or the lemma.
- Each pair shares a noun and a reference scale in the artwork so the contrast is visible on separate cards.
- The topic is not added to `topics.json` until its words, artwork, and audio are approved and complete.
- No new game engine: the current content schema, audio pipeline, and mode selection handle this topic.

## Candidate set (16 words = 8 pairs)

| Pair | Cards |
|---|---|
| Size | `velký slon`, `malý slon` |
| Length | `dlouhý had`, `krátký had` |
| Height | `vysoký dům`, `nízký dům` |
| Speed | `rychlý vlak`, `pomalý šnek` |
| Temperature | `horký čaj`, `studený čaj` |
| Wet/dry | `mokrý pes`, `suchý pes` |
| Clean/dirty | `čistý talíř`, `špinavý talíř` |
| Emotion | `veselý kluk`, `smutný kluk` |

Reserve pairs for later or swaps: `široká cesta` / `úzká cesta`, `plný koš` / `prázdný koš`, `starý dům` / `nový dům`.

## TODO: regenerate Protiklady in ElevenLabs Kristýna

- Wait until the ElevenLabs MCP free quota resets on **2026-12-30 21:28 UTC** (or upgrade the workspace).
- Generate all 164 Protiklady clips through the **ElevenLabs MCP**, voice `ddTFUOkzYhNsqPMyUMfA` on `eleven_v4`. Do not use the direct ElevenLabs API key.
- Replace the temporary Azure Vlasta clips and update their audio-manifest provider/voice fields.
- Run `npm run check:assets`, tests, build, and redeploy.

## Approval gate

1. Product owner reviews `words.html` or the list above.
2. Lock the 16 labels and wording. Mark `docs/word-candidates/protiklady.json` as `words-approved`.
3. Only then generate artwork and audio.

## After approval

1. Copy the approved candidate to `public/content/protiklady.json`; keep version 4 and add `reveal`, art-direction fields, and placeholder metadata.
2. Generate 16 illustrations with the same style/reference rules as the other topics. For each pair, use the same framing and the same reference object; do not generate art before approval. **Done 2026-12-29:** regenerated the full set in the approved white-ground, medium-ink style.
3. Review the illustrated cards; regenerate any pair whose contrast is unclear.
4. Generate ElevenLabs Kristýna audio for 16 prompts, 48 descriptions, 16 facts, 16 corrections, 16 reveals, and the topic intro.
5. Add `protiklady` to `public/content/topics.json`, run `npm run check:assets`, `npm test`, `npm run build`, and the Python assetgen checks.
6. Deploy through the normal GHCR + Portainer flow.

## Validation additions already implemented

- `lemma` and `wordType` are accepted in app content types.
- Runtime content validation rejects a description containing the word's `lemma`.
- Build-time `check-assets` rejects the same leak.
- Assetgen's Pydantic model accepts `lemma` and rejects it in descriptions.
