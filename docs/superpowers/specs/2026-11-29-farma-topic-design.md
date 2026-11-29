# Farma — topic redesign

**Date:** 2026-11-29
**Status:** draft for native-speaker review
**Topic:** Farma (display name; internal content id stays `zemedelske-stroje` for asset-path stability)

## 1. Intent

The child already knows the basic farm nouns. The next step is vocabulary enrichment with **related farm concepts**: buildings, crops, seeds and farm-specific machines. The topic grows from “agricultural machines” into “farm as such”, while keeping the strong modern-machinery cards.

The visual direction stays the same: modern 2020s machines and farm subjects drawn in the old hand-inked, cross-hatched, soft-watercolour style on aged paper.

## 2. Final 16 words

| # | Word | Kind | Status |
|---|------|------|--------|
| 1 | traktor | machine | keep, refresh with driver/action |
| 2 | kombajn | machine | keep, refresh with driver/action |
| 3 | pluh | machine | keep, action reference |
| 4 | secí stroj | machine | keep, action reference |
| 5 | postřikovač | machine | keep, action reference |
| 6 | přívěs | machine | keep, action reference |
| 7 | nakladač | machine | keep, refresh with driver/action |
| 8 | sekačka | machine | keep as ride-on mower with driver |
| 9 | cisterna | machine | keep, attach to tractor with driver |
| 10 | balíkovač | machine | new; replaces `mlátička` |
| 11 | stodola | building | new |
| 12 | silo | building | new |
| 13 | kravín | building | new |
| 14 | obilí | crop | new |
| 15 | semínko | seed | new |
| 16 | kurník | building | new; replaces `slepice` |

Removed: `mlátička`, `válec`, `brány`, `rozmetadlo`, `sběrací vůz`, `mulčovač`, `dojicí stroj`.

## 3. Category copy

- Name: **Farma**
- Intro: **„Farma! Najdeme stroje, zvířata a místa na farmě.“**
- Menu hint: **„Stroje, zvířata a místa na farmě.“**

## 4. New word content (draft for native review)

### balíkovač

- `descriptions`:
  1. Je to stroj, který jezdí po poli a sbírá pokosenou trávu.
  2. Vpředu má sběrač, který nabírá trávu, a uvnitř ji mačká do velkého kulatého balíku.
  3. Vzadu se otevře víko a na pole vypadne velký kulatý balík. Je to stroj, který dělá balíky z trávy.
- `fact`: Balíkovač mačká trávu do velkých kulatých balíků.
- `correct`: To je balíkovač.

### stodola

- `descriptions`:
  1. Je to velká budova na farmě. Uvnitř je seno a sláma.
  2. Má velká vrata a vysokou střechu. Vejde se do ní spousta sena.
  3. Stojí u pole a chrání úrodu před deštěm. Poznáš ji podle velkých vrat.
- `fact`: Ve stodole se skladuje seno a sláma.
- `correct`: To je stodola.

### silo

- `descriptions`:
  1. Je to vysoká věž na farmě. Uvnitř se skladuje zrní.
  2. Má válcový tvar a stojí na farmě. Zrní se do něj sype shora.
  3. Je to velká zásobárna pro zrní. Poznáš ji podle vysokého válce.
- `fact`: V silu se skladuje zrní nebo krmivo.
- `correct`: To je silo.

### kravín

- `descriptions`:
  1. Je to velká budova na farmě. Bydlí v ní krávy.
  2. Uvnitř jsou stání a velká vrata. Krávy tam dostávají jídlo.
  3. Poznáš ji podle dlouhé střechy. Je to domov pro krávy.
- `fact`: none. The correct/reveal feedback uses only the target phrase; the app must skip the fact audio when this field is empty.
- `correct`: To je kravín.

### obilí

- `descriptions`:
  1. Jsou to zlaté klasy na poli. Uvnitř mají zrníčka.
  2. Má dlouhé stonky a na konci klasy. Dělá se z něj mouka.
  3. Na poli tvoří zlaté moře. Sklízí se velkým strojem.
- `fact`: Z obilí se mele mouka a peče chléb.
- `correct`: To je obilí.

### semínko

- `descriptions`:
  1. Je to malé zrnko, ze kterého vyroste rostlina.
  2. Má tvrdý obal a uvnitř malý zárodek. Vysévá se do půdy.
  3. Je mnohem menší než fazole. Když ho zasadíš, vyroste z něj květina nebo rostlina.
- `fact`: Ze semínka vyroste nová rostlina.
- `correct`: To je semínko.

### kurník

- `descriptions`:
  1. Je to malý domeček na farmě. Bydlí v něm slepice.
  2. Má malá vrata a uvnitř hnízda. Slepice tam snášejí vejce.
  3. Poznáš ho podle malých dvířek a slepic kolem. Je to domov pro slepice.
- `fact`: V kurníku slepice snášejí vejce.
- `correct`: To je kurník.

`kravín` is the only word without a fact. The audio pipeline should skip `-fact` when `fact` is empty; the correct and reveal sequences already tolerate a missing audio URL, but `check-assets` and the content model must allow an empty fact.

## 5. Art direction

- Modern 2020s machines; the technique is vintage, not the machinery.
- John Deere where a real John Deere model fits; otherwise John Deere green/yellow.
- Towed implements hitched to a John Deere tractor, driver visible.
- Self-propelled machines with an operator.
- Action shots: plough turning soil, drill seeding, sprayer mist, trailer in harvest, roller/harrow working, spreader spreading, forage wagon collecting, mulcher/mower cutting, baler making a bale.
- Calm farm background: field, low horizon, a few trees, open sky; no busy clutter.
- The target machine is the hero; the tractor is partially visible/context.
- Buildings and crops: stodola, silo, kravín, kurník, obilí, semínko. No drivers there; animals only where they help recognition (cows at the cowshed, hens at the henhouse).
- No text, captions, invented logos or borders. Approved John Deere badges are allowed.
- 1024×1024, WebP for the app, old-school ink/watercolour style.

## 6. Reference workflow

1. Find real manufacturer/Commons action photos.
2. Show them in the artwork gallery for approval.
3. Upload the approved reference to Recraft and run image-to-image with the approved style prompt/custom style.
4. Review generated candidates in the gallery.
5. Only approved candidates move into `public/assets/images`.
6. Keep source URLs and licenses in a review manifest; do not ship the source photos.

## 7. Asset migration

- Remove old image and audio assets for the seven removed words.
- Keep the existing audio for the nine kept machines (their descriptions/facts do not change).
- Add 7 new word sets: `balikovač` plus six farm words.
- Regenerate the category intro audio because the category copy changes.
- Remove stale audio/image manifest entries; `check-assets` must report 16 images and 116 audio clips.
- The content file stays `public/content/zemedelske-stroje.json`; only the display name/intro change.
- Update `MenuScreen` hint text, README and design docs.

## 8. Animation phase (after stills are approved)

- One short silent MP4 per approved card, about 2 seconds, square, H.264.
- Start from the illustrated card so the style does not jump.
- Towed implements move with the tractor; self-propelled machines drive/work; buildings/crops have subtle motion (doors, grain, wheat, hens).
- `autoplay muted playsinline loop`, poster = card image.
- Static image fallback; respect `prefers-reduced-motion`.
- GIF is not used; MP4 is much smaller and sharper.

## 9. Decisions already made

- `kravín` stays; the child knows `kráva`.
- `kurník` replaces `slepice` to keep the related-term focus.
- `přívěs` and `cisterna` both stay; one is a general trailer, one a tanker.
- `sekačka` stays the approved ride-on mower with a driver unless changed.
- The approved five will be refreshed with drivers/action for consistency.
- The live app stays on the current set until the new assets are ready.

## 10. Open items for native review

- Czech wording of the seven new word sets above.
- Whether `silo` should be described as a tower or a modern metal silo (the image will decide).
- Whether the cow/hen context in `kravín`/`kurník` is welcome, or the buildings should be empty.
- Whether `obilí` should show a field or a close-up of ears; planned: close-up ears with a field behind.
- Whether `semínko` should show a sprout or dry seeds; planned: one sprouting seed among a few dry seeds.
