# Illustration style guide

The files in this folder are the single source of truth for the visual style.

| File | Purpose |
|---|---|
| `style-prompt.txt` | The style block. Prepended to every image and animation prompt. |
| `negative-prompt.txt` | What must not appear. Appended to every prompt. |
| `style-reference-subject.txt` | The subject of the one style-reference image. |
| `style-guide.md` | This document: palette, rules, review checklist. |
| `recraft-style.json` | Recraft model, approved settings, reference, and retired styles. |

Do not copy the style prompt into individual prompts. The tools load it from here, so every asset uses the same text. If the style changes, change it in one place and regenerate.

## Approved look: botanical-lithograph technique, modern subject, white ground

The approved style is a modern hand-inked and watercolored encyclopedia illustration. It borrows the **engraving precision and restrained color of 19th-century botanical lithographs**, not their aged paper or antique subjects.

Approved on 2026-12-29 with the medium ink-density test:

- **Ground:** clean bright white. No cream paper, yellow cast, sepia, stains, or aged-paper texture.
- **Ink density:** medium. Clear black contours, balanced fine crosshatching in shadows and some midtones, visible watercolor washes.
- **Color:** natural, restrained saturation. Clear and lively, not neon, not washed out.
- **Botanical reference:** technique only. No decorative leaves, berries, flowers, or props unless they are the subject itself.
- **Subject age:** contemporary 2020s people, objects, clothes, and machines. The technique is historical; the subject is not.
- **Background:** mostly clean white. A small patch of ground, grass, or simple context is allowed when the subject needs it.
- **Composition:** centered, complete, uncropped, about 70% of the frame, square 1:1 at 1024×1024.

### Recraft recipe

Use `recraftv4_1_raster` with **no** `input_style_id` or `input_style`. Prepend `style-prompt.txt` to every subject prompt. See `recraft-style.json` for the full recipe and the retired custom styles.

Two custom styles are retired:

- `Slovicka old encyclopedia` (`2effd99f-8a91-4e2b-ad17-461765657c1d`) produced aged yellow paper and muted sepia colors.
- `Slovicka botanical lithograph modern` (`eea548cd-f349-4155-bb8b-ca7018fc70ed`) copied the reference's cream paper, border, and plate captions.

Do not reuse either style.

### Current coverage

- **Protiklady:** all 16 cards use this approved style.
- **Farma and Doprava a cestování:** still use the earlier aged-paper set; regenerate them in this approved style later.

## The one rule

A consistent style comes from four things staying the same:

1. The same **style prompt**.
2. The same **technique reference and subject rules**.
3. The same **model and settings**.
4. The same **post-processing** (resize, crop, background).

If one changes, regenerate a sample and get approval before regenerating a full topic.

## Palette

| Name | Hex | Use |
|---|---|---|
| Clean white | `#FFFFFF` | Background |
| Ink black | `#1E1E1C` | Contours, crosshatching, small shadow accents |
| Warm brown | `#8A6240` | Wood, fur, soil, warm shadows |
| Amber | `#C98A35` | Tea, bread, warm accents |
| Soft blue | `#6F93B7` | Water, sky accent, cool shadows |
| Muted green | `#6F986C` | Grass, leaves, plants |
| Golden yellow | `#D6B45C` | Warm highlights, straw, grain |
| Vermilion | `#C75D48` | Small strong accents, trains, fruit |

Keep color clear but restrained. No neon, no oversaturation, no muddy sepia wash, no yellow paper cast. White should stay bright and clean.

## Composition

- One clear target per image, or one deliberate comparison pair. The target fills about 70% of the frame.
- Centered, complete, uncropped. Generous white margin.
- Clean bright white ground with fine crosshatching and transparent watercolor washes.
- A small patch of ground, grass, or simple context is allowed when it helps the subject read. Keep it small and do not add a full landscape unless the scene needs one.
- Soft diffuse light; gentle ink shadows, no glossy plastic.
- Consistent three-quarter view from the front-left, slightly above the subject, unless a straight front view reads better.
- No busy scenery, decorative botanical props, or unrelated objects.
- A small function cue attached to the subject is allowed: soil under a plow, steam over tea, droplets around a wet dog. It must not introduce another vocabulary word.
- No text, letters, numbers, logos, brand names, watermarks, borders, frames, or fake plate captions.
- 1:1 composition, 1024×1024. The app can crop to 4:3 or square.

## Characters

- Use friendly, stylized characters with natural features and diverse skin tones.
- No photorealistic faces, no uncanny detail.
- For body parts, use one consistent character across the whole category and highlight the target part with a soft glow or ring.
- Avoid stereotypes in jobs and roles: show women and men in different professions, different ages, different skin tones.
- Keep clothing modern and current: plain T-shirts, hoodies, jeans, shorts, sneakers, modern workwear. No period costumes.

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
- For `mokrý`, show `a modern dog shaking off water, droplets flying`, not just "wet".

## Negative prompt

The negative prompt is shared. Add word-specific conflicts through `visualConflicts` in the manifest. For example, the `traktor` entry lists `pluh`, `přívěs`, and `kombajn`, so the prompt explicitly rules them out.

The tools append `visualConflicts` to the final prompt. Keep the list short: the other words in the same category that naturally appear in the scene.

## Style reference workflow

1. Run `npm run style-reference` with the provider you will use for the real images.
2. Review the result against this guide. If it is wrong, adjust `style-prompt.txt` or the reference subject and regenerate.
3. Keep the approved reference image. Copy it to `style/style-reference.png` and commit it. Use it as the image reference for every subsequent generation (image-to-image or the provider's reference feature). If the provider's API accepts a reference image, set `IMAGE_REFERENCE=style/style-reference.png` and add `"reference":"{{reference}}"` to `IMAGE_BODY`.
4. Use the same model and settings.
5. Generate one test word and compare it side by side with the reference before generating the rest. Use `vysoky-dum` or `horky-caj` for a quick style check.

The style-reference prompt is assembled from `style-prompt.txt` + `style-reference-subject.txt` + `negative-prompt.txt`. Do not edit a separate copy.

## Review checklist

For every generated image:

- [ ] Recognizable in about one second at card size.
- [ ] The target is the only obvious subject.
- [ ] No other target words from the same category are recognizable.
- [ ] No text, letters, numbers, logos, or watermarks.
- [ ] Matches the medium ink density, restrained watercolor color, clean white ground, and camera of the approved style.
- [ ] No aged paper, cream ground, sepia cast, yellow cast, border, caption, or decorative botanical props.
- [ ] Subject, clothes, and props look current and modern, not vintage or antique.
- [ ] The whole object is visible; nothing important is cropped.
- [ ] The object is accurate: a child who loves the topic will notice wrong parts.
- [ ] Safe, friendly, inclusive; no scary details, no stereotypes.
- [ ] No AI artifacts: extra wheels, extra limbs, melted parts, floating objects.
- [ ] Background supports the subject without clutter or masking problems.

If an image fails, fix the subject prompt first, then the reference, then the style prompt. Do not fix individual images by hand unless you also update the prompt, or the style will drift.

## Animation rules

Animations are optional and only for words that need motion. Use the same style prompt and the same style-reference image as the still.

- Short, seamless loop, 1–3 seconds.
- Gentle motion: idle bob, slight rotation, small function cue (dust, grain, water, steam).
- No camera cuts, no camera shake, no zoom.
- No new objects, no text, no logos.
- The still image and the animation must match exactly in style, lighting, and background.
- Export MP4/WebM for the app; GIF only if necessary.

## Per-category notes

### Agriculture machinery (`Zemědělské stroje`)

- Accuracy matters. Use reference photos of current 2020s machines.
- The drawing technique is historical; the machines are modern. Do not make a modern machine look antique.
- Distinct silhouettes and colors: tractor green/yellow (modern John Deere-style), combine green/yellow, plow blue, seeder red, sprayer yellow, trailer green, loader yellow, mower red.
- Show the whole machine. A child who loves machinery will notice a missing wheel, a wrong header, or a tractor that is not a tractor.
- Do not attach a tractor to an implement unless the word is the tractor. The implement cards must stand alone.
- Modern manufacturer badges are allowed where approved (for example John Deere). Avoid invented lettering, captions, and random text.

### Transport (`Doprava a cestování`)

- Show current 2020s vehicles and street furniture, not retro vehicles.
- One clear silhouette per card; avoid a second vehicle unless the scene needs it.
- Use small ground or sky patches only when they help the vehicle read.
- No route signs with legible text, no license plates, no brand logos.

### Protiklady (opposites)

- Each pair shares a noun and a clear visual scale: the same child, a comparable branch, a visible height difference, the same table or setting where possible.
- Both cards must remain understandable on their own; the contrast must be obvious at a glance.
- Keep the approved clean white ground, medium ink density, and restrained watercolor palette.
- No decorative botanical props or leaves around objects.
- Example pairs: huge elephant beside a small child vs calf beside the same child; hot ceramic cup with steam vs the same ceramic cup with ice cubes; clean plate vs dirty plate; happy boy vs sad boy.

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
