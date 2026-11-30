# Illustration style guide

The files in this folder are the single source of truth for the visual style.

| File | Purpose |
|---|---|
| `style-prompt.txt` | The style block. Prepended to every image and animation prompt. |
| `negative-prompt.txt` | What must not appear. Appended to every prompt. |
| `style-reference-subject.txt` | The subject of the one style-reference image. |
| `style-guide.md` | This document: palette, rules, review checklist. |

Do not copy the style prompt into individual prompts. The tools load it from here, so every asset uses the same text. If the style changes, change it in one place and regenerate.

## Recraft custom style

The approved old-encyclopedia look is saved as a reusable Recraft style:

- **Name:** Slovicka old encyclopedia
- **Style ID:** `2effd99f-8a91-4e2b-ad17-461765657c1d`
- **Model:** `recraftv4_1_raster`
- **Recipe:** `tools/assetgen/style/recraft-style.json`

Use it by passing `input_style_id` to Recraft `generate_image` or `image_to_image`; do not also pass `input_style`. The prompt should describe the subject, modern machine design, action, driver and simple farm background. Do not re-describe the style in the prompt.

## The one rule

A consistent style comes from four things staying the same:

1. The same **style prompt**.
2. The same **style-reference image** (used as an image reference, if the provider supports it).
3. The same **model, seed, and sampler settings**.
4. The same **post-processing** (resize, crop, background).

If one changes, regenerate the style reference and re-check a sample before regenerating everything.

## Palette

| Name | Hex | Use |
|---|---|---|
| Cream | `#F7F1E7` | Background, cards |
| Soft red | `#D95C4A` | Tractor, accents, warmth |
| Muted green | `#7FAE7A` | Combine, trailer, plants |
| Mustard yellow | `#E6B85C` | Loader, sprayer, highlights |
| Dusty blue | `#6E9CC4` | Plow, water, cool accents |
| Warm brown | `#B08968` | Soil, wood, shadows |

Keep the palette warm and low-saturation. No neon, no pure black, no pure white.

## Composition

- One target per image. The target fills about 70% of the frame.
- Centered, complete, uncropped. Generous empty margin.
- Aged-paper cream ground with fine crosshatching and a subtle watercolor wash.
- A simple field or farmyard setting with a low horizon and a soft crosshatched sky is allowed.
- Soft diffuse daylight; gentle ink shadows, no glossy plastic.
- Consistent three-quarter view from the front-left, slightly above the subject. For flat objects, clothing, and body-part close-ups, a straight front view is allowed.
- No busy scenery, no extra props, no other target words.
- A small function cue attached to the subject is allowed: soil under a plow, grain in a combine, water in a watering can. It must not introduce another vocabulary word.
- No text, letters, numbers, logos, brand names, watermarks, borders, or frames.
- 1:1 composition, 1024×1024. The app can crop to 4:3 or square.

## Characters

- Use friendly, stylized characters with soft rounded features and diverse skin tones.
- No photorealistic faces, no uncanny detail.
- For body parts, use one consistent character across the whole category and highlight the target part with a soft glow or ring.
- Avoid stereotypes in jobs and roles: show women and men in different professions, different ages, different skin tones.

## Subject prompts

Each word in the asset manifest has a `subject` field. Write it as a short, literal art brief in English:

- What the object is.
- Its most recognizable shape and color.
- The view.
- What must not be attached or included.

Examples:

- `a red Czech farm tractor, complete machine, three-quarter front-left view, no trailer, no plow attached, no other machines`
- `a blue reversible plow, complete implement, three-quarter front-left view, no tractor attached, no other machines`
- `a green and yellow combine harvester with a wide header, complete machine, three-quarter front-left view, no tractor, no trailer, no other machines`

Avoid abstract adjectives and verbs in the subject. Show the concrete scene:

- For `pohodlný`, show `a soft armchair with a cushion, clearly comfortable and inviting`, not "comfortable".
- For `zametat`, show `a broom sweeping dust into a small pile, a clear action pose`, not "sweeping".
- For `mokrý`, show `a yellow raincoat with visible water droplets`, not "wet".

## Negative prompt

The negative prompt is shared. Add word-specific conflicts through `visualConflicts` in the manifest. For example, the `traktor` entry lists `pluh`, `přívěs`, and `kombajn`, so the prompt explicitly rules them out.

The tools append `visualConflicts` to the final prompt. Keep the list short: the other words in the same category that naturally appear in the scene.

## Style reference workflow

1. Run `npm run style-reference` with the provider you will use for the real images.
2. Review the result against this guide. If it is wrong, adjust `style-prompt.txt` or the reference subject and regenerate.
3. Keep the approved reference image. Copy it to `style/style-reference.png` and commit it. Use it as the image reference for every subsequent generation (image-to-image or the provider's reference feature). If the provider's API accepts a reference image, set `IMAGE_REFERENCE=style/style-reference.png` and add `"reference":"{{reference}}"` to `IMAGE_BODY`.
4. Use the same model and seed where possible.
5. Generate one test word (for example, `traktor`) and compare it side by side with the reference before generating the rest.

The style-reference prompt is assembled from `style-prompt.txt` + `style-reference-subject.txt` + `negative-prompt.txt`. Do not edit a separate copy.

## Review checklist

For every generated image:

- [ ] Recognizable in about one second at card size.
- [ ] The target is the only obvious object.
- [ ] No other target words from the same category are recognizable.
- [ ] No text, letters, numbers, logos, or watermarks.
- [ ] Matches the ink hatching, watercolor tint, aged paper, palette, and camera of the style reference.
- [ ] The whole object is visible; nothing important is cropped.
- [ ] The object is accurate: a child who loves the topic will notice wrong parts.
- [ ] Safe, friendly, inclusive; no scary details, no stereotypes.
- [ ] No AI artifacts: extra wheels, extra limbs, melted parts, floating objects.
- [ ] The field or farmyard background supports the machine without clutter or masking problems.

If an image fails, fix the subject prompt first, then the reference, then the style prompt. Do not fix individual images by hand unless you also update the prompt, or the style will drift.

## Animation rules

Animations are optional and only for words that need motion. Use the same style prompt and the same style-reference image as the still.

- Short, seamless loop, 1–3 seconds.
- Gentle motion: idle bob, slight rotation, small function cue (dust, grain, water).
- No camera cuts, no camera shake, no zoom.
- No new objects, no text, no logos.
- The still image and the animation must match exactly in style, lighting, and background.
- Export MP4/WebM for the app; GIF only if necessary.

## Per-category notes

### Agriculture machinery (`Zemědělské stroje`)

- Accuracy matters. Use reference photos of current 2020s machines.
- The drawing technique is vintage; the machines are modern. Do not make a modern machine look antique.
- Distinct silhouettes and colors: tractor green/yellow (modern John Deere-style), combine green/yellow, plow blue, seeder red, sprayer yellow, trailer green, loader yellow, mower red.
- Show the whole machine. A child who loves machinery will notice a missing wheel, a wrong header, or a tractor that is not a tractor.
- Do not attach a tractor to an implement unless the word is the tractor. The implement cards must stand alone.
- Modern manufacturer badges are allowed where approved (for example John Deere). Avoid invented lettering, captions, and random text.

### Body parts (`Tělo`)

- One consistent character across the category.
- Show the part clearly; mute the rest of the body slightly.
- Use a soft glow or ring, not an arrow or text.
- No medical realism, no cutaway, no skeleton.

### Adjectives (`pohodlný`, `mokrý`, `pruhovaný`, …)

- Show a noun phrase, not a bare adjective: `pohodlné křeslo`, `mokrá bunda`, `pruhované tričko`.
- The property must be obvious at a glance: a deep cushion, water droplets, clear stripes.
- Avoid using another target word as the noun. Use a non-target noun from the same category.

### Buildings (`kostel`, `radnice`, `knihovna`, …)

- Use iconic features, not signs: a cross, a tower, books in a window, a mail slot, a green cross, bread in a bakery window.
- No text on the building, no street signs with legible words.
- Keep the building whole and recognizable; avoid generic European blocks.

### Verbs (`zametat`, `oblékat`, `brzdit`, …)

- Show one clear action with a strong silhouette.
- Use minimal props; avoid props that are target words in the same category.
- A short animation is often the clearest way to show a verb. Use it only when the still is ambiguous.

### Food (`Jídlo`)

- Show the food alone, not a brand package.
- Avoid other target foods in the same image.
- For actions (`krájet`, `loupat`, `míchat`, `péct`), use neutral props that are not target words.

### Clothing (`Oblečení`)

- Show one garment, flat or on an invisible mannequin, not a full outfit.
- For `pruhovaný` and `mokrý`, use a non-target garment.
- No logos, no text on the fabric.

## Placeholder assets

The `mock` provider writes deliberately simple SVG placeholders: a colored card, an emoji icon, and a `PLACEHOLDER` badge. They do not show the target word. They are for testing the game loop and the asset pipeline, not for the child's final experience. The agriculture topic now uses the Recraft WebP set; replace mock placeholders with real images before treating another topic as a visual test.
