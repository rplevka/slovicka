# Asset generation toolkit

Build-time tools for the Slovíčka vocabulary game. They produce the three kinds of assets the game needs:

- **Speech** — Czech prompts, facts, category intros, and UI lines.
- **Images** — one illustration per word.
- **Animations** — optional short loops for words that need motion.

The game never calls these tools. They write static files into `public/assets/`, which the web app serves.

The most important part is the **style prompt**. Every image and animation is generated from the same style block in `style/style-prompt.txt`, plus the same style-reference image. That is how the 176 illustrations stay consistent.

The approved look uses the botanical-lithograph technique with a clean bright white ground, restrained watercolor color, medium ink density, and modern 2020s subjects. It uses `recraftv4_1_raster` directly without a custom style. See `style/recraft-style.json` for the recipe and retired custom styles; do not pass their IDs as `input_style_id`.

## Stack

Python 3.14+ with:

- **Click** — subcommands, help, option validation.
- **Pydantic** — manifest validation.
- **httpx** — TTS/image/animation APIs.
- **Pillow** — image dimensions and future optimization.
- **PyYAML** — YAML manifests as well as JSON.
- **python-dotenv** — `.env` loading.
- **tenacity** — retries for transient HTTP errors.

Tests use **pytest** and **respx**; lint/format uses **ruff**.

## Quick start

From `tools/assetgen`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
cp .env.example .env
```

Or with `uv`:

```bash
uv sync
```

Then:

```bash
# Placeholder assets + all prompts, no network.
# Use a temp output so you do not overwrite committed production assets:
.venv/bin/python -m assetgen all --provider mock --out ../../.tmp/mock-assets

# Or write prompts only, for manual image generation:
.venv/bin/python -m assetgen images --provider manual
.venv/bin/python -m assetgen animations --provider manual

# Style reference prompt/image:
.venv/bin/python -m assetgen style-reference --provider mock
```

The installed console script is also available:

```bash
.venv/bin/assetgen --help
```

## Commands

| Command | What it does |
|---|---|
| `assetgen tts` | Czech speech for prompts, facts, words, reveals, category intro, UI |
| `assetgen images` | Illustrations, or prompt-only files |
| `assetgen animations` | Optional short loops |
| `assetgen style-reference` | The one-shot style image |
| `assetgen all` | TTS + images + animations |
| `assetgen check` | Verify that expected files exist |

Common options: `--manifest`, `--out`, `--ids`, `--force`, `--dry-run`, `--check`, `--prune`, `--concurrency`.
Per-command options: `--provider`, `--model`, `--voice`, `--format`, `--size`, `--seed`, `--reference`, `--prompts-out`, `--style-out`, `--only`, `--no-transcripts`, `--print-prompts`, `--style-reference`, `--skip-tts`, `--skip-images`, `--skip-animations`.

Run `assetgen <command> --help` for details.

## Outputs

```
public/assets/
  audio/                 # WAV placeholders from the mock TTS
  images/                # SVG placeholders from the mock image provider
  animations/            # animated SVG placeholders
  audio/tts-manifest.json
  images/images-manifest.json
  animations/animations-manifest.json

tools/assetgen/output/
  prompts/style-reference.txt
  prompts/<category>/<word>-image.txt
  prompts/<category>/<word>-animation.txt
  prompts/<category>/prompts.md
  prompts/<category>/animations.md
  style-reference.svg    # placeholder style reference
```

`output/` is git-ignored. Copy the approved style reference to `style/style-reference.png` when you have one.

## Modes

Each tool has a provider selected by CLI flag or `.env`.

| Provider | TTS | Images | Animations |
|---|---|---|---|
| `mock` | Short-beep WAV | SVG placeholder card | Animated SVG placeholder |
| `manual` | — | Writes prompts only | Writes prompts only |
| `http` | Calls `TTS_URL` | Calls `IMAGE_URL` | Calls `ANIMATION_URL` |
| `azure` | Azure Speech SSML | — | — |
| `elevenlabs` | ElevenLabs text-to-speech | — | — |

Use `mock` for the game skeleton and pipeline tests. Use `manual` until you have an image generator. Use `http` when the endpoint and credentials are ready.

`assetgen all --provider manual` uses mock TTS and manual images/animations, so you get audio placeholders plus all prompts.

## The style workflow

1. **Generate the style reference first.**
   ```bash
   .venv/bin/python -m assetgen style-reference
   ```
   With `mock`, this writes `output/style-reference.svg` — a palette card, not real art. With a real provider, it produces the image that defines the style.

2. **Review the reference** against `style/style-guide.md`. Change `style/style-prompt.txt` or `style/style-reference-subject.txt` and regenerate until it is right.

3. **Keep the reference.** Copy the approved image to `style/style-reference.png` and commit it. Use it as the image reference (image-to-image or the provider's reference feature) for every word. The `output/` folder is for drafts and is git-ignored.

4. **Use the same settings.** Same model, same seed where possible, same size, same post-processing. A different model or seed will drift even with the same prompt.

5. **Generate one test word** (`traktor`) and compare it side by side with the reference. Only then generate the rest.

6. **Review every image** with the checklist in `style/style-guide.md`.

The tools always write the prompts, even when they also generate files. So you can switch providers without losing the prompt work.

## Style prompt

`style/style-prompt.txt` is the single source of truth. Do not copy it into individual prompts; the tools load it and prepend it.

The final image prompt is:

```
<style-prompt.txt>

SUBJECT: <word.subject>
COMPOSITION: <word.composition>
Do not include any of these other target words as recognizable objects: <visualConflicts>.
MUST NOT CONTAIN: <negative-prompt.txt>.
```

The animation prompt adds a `MOTION` block and animation rules.

The style reference prompt is:

```
<style-prompt.txt>

SUBJECT: <style-reference-subject.txt>
PURPOSE: this single image defines the visual style...
MUST NOT CONTAIN: <negative-prompt.txt>.
```

## Asset manifest

The example is `asset-manifest.example.json`. JSON and YAML are both supported. It contains the first topic and eight words. Copy it per category, or generate it later from the game's content YAML.

Each word:

```json
{
  "id": "traktor",
  "label": "traktor",
  "prompt": "Kde je traktor?",
  "descriptions": [
    "Je to velký stroj na velkých kolech. Jezdí po poli a pomáhá farmářům.",
    "Má kabinu, motor a vzadu závěs. Tahá za sebou různé nářadí.",
    "Bývá červený a na poli ho uvidíš nejčastěji. Je to stroj, který táhne ostatní nářadí."
  ],
  "fact": "Traktor tahá pluh.",
  "correct": "To je traktor.",
  "reveal": "To je ono. Tady je traktor.",
  "subject": "a red Czech farm tractor, complete machine, three-quarter front-left view, no trailer, no plow attached, no other machines",
  "composition": "single object, centered, whole machine visible, fills about 70% of the frame",
  "visualConflicts": ["pluh", "přívěs", "kombajn"],
  "animation": "gentle idle: the tractor vibrates slightly, wheels still, no camera movement; seamless loop; no new objects",
  "placeholderIcon": "🚜",
  "placeholderColor": "#D95C4A"
}
```

- `id` must be an ASCII slug; it becomes the file name.
- `prompt` is the spoken word-mode assignment, for example `Kde je traktor?`. It is optional in the generic manifest but required by the app's build check.
- `promptVariants` is an optional list of extra word-mode assignments using the same word, e.g. alternate phrasings for Protiklady. Each one is unique, non-empty, and generates an extra clip at `<word>-prompt-2.mp3`, `<word>-prompt-3.mp3`, and so on.
- `descriptions` are 2–3 Czech clues. The first is the description-mode assignment; each miss advances to the next. They must not contain the target word.
- `label` is the word shown in word mode and revealed after a correct answer or reveal in description mode.
- `fact` is Czech; it is spoken and written after the answer. The descriptions are spoken and written instead of the target word.
- `correct` and `reveal` are optional natural phrases; the templates supply defaults. Use them for irregular grammar, for example `To jsou brány.`
- `subject` and `composition` are English art direction.
- `visualConflicts` are other target words that must not appear in the image.
- `animation` is optional; omit it if the word does not need motion.
- `placeholderIcon` and `placeholderColor` are only for mock placeholders.

Pydantic validates required fields, unique word IDs, ASCII slugs, `depictability` 1–5, and `review` values. YAML files with the same shape work too.

## TTS

Fill in `.env`:

```dotenv
TTS_PROVIDER=http
TTS_URL=https://your-tts.example/v1/speech
TTS_API_KEY=...
TTS_VOICE=cs-CZ-VlastaNeural
TTS_FORMAT=mp3
```

The default request body is:

```json
{"text":"{{text}}","voice":"{{voice}}","model":"{{model}}","format":"{{format}}"}
```

If your API expects a different body, set `TTS_BODY`. If the response is JSON rather than raw audio, set `TTS_RESPONSE_TYPE=json`, `TTS_RESPONSE_PATH` (for example `data.audio` or `audio_url`), and `TTS_RESPONSE_ENCODING` (`base64` or `url`). If the shape is unusual, edit `assetgen/providers/tts.py`; it is the only place that knows the API.

Auth defaults to `Authorization: Bearer`. Set `TTS_AUTH_HEADER` and `TTS_AUTH_SCHEME` for other schemes; `TTS_AUTH_SCHEME=none` sends the key without a scheme.

### Azure Speech

Azure Speech uses SSML and an `Ocp-Apim-Subscription-Key` header, so use the dedicated provider:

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

The native Czech Azure voices are only `cs-CZ-VlastaNeural` (female) and `cs-CZ-AntoninNeural` (male). `Luna` is English (`en-US-LunaNeural`), not Czech. Some multilingual voices list `cs-CZ` as a secondary locale (for example `en-US-AvaMultilingualNeural` and `en-US-EmmaMultilingualNeural`), but they read Czech with a foreign accent and are not a good default for a native child. Neither native Czech voice exposes styles or roles, so the provider tunes SSML `prosody` rate/pitch and `mstts:silence` instead. The defaults shorten sentence-boundary pauses; set a silence value to `-1` to omit that element. Azure still pads short utterances to a minimum length, so `TTS_TRIM_SILENCE=true` trims leading/trailing silence with ffmpeg after synthesis (`TTS_TRIM_LEADING_MS`, `TTS_TRIM_TRAILING_MS`, `TTS_TRIM_THRESHOLD_DB`). For higher fidelity than the default 24 kHz/48 kbps MP3, set `AZURE_OUTPUT_FORMAT` to `audio-48khz-192kbitrate-mono-mp3` and regenerate the clips.

If the custom endpoint is unavailable, use `https://<region>.tts.speech.microsoft.com/cognitiveservices/v1`. `TTS_BODY` and `TTS_RESPONSE_*` are not used for Azure; the provider builds the SSML and reads the audio bytes.

The tool skips files whose text, voice, model, provider, and format hash match the existing manifest. Use `--force` to regenerate.

Generated files:

```
audio/<category>/<word>-desc-1.mp3
audio/<category>/<word>-desc-2.mp3
audio/<category>/<word>-desc-3.mp3
audio/<category>/<word>-prompt.mp3
audio/<category>/<word>-fact.mp3
audio/<category>/<word>-correct.mp3
audio/<category>/<word>-reveal.mp3
audio/categories/<category>-intro.mp3
audio/ui/<id>.mp3
```

A `.txt` transcript is written next to each file for review. Disable with `--no-transcripts`.

## Images

Until you have a generator, use:

```bash
.venv/bin/python -m assetgen images --provider manual
```

This writes one prompt per word and a readable `prompts.md`. Generate the images in any tool, then put them at:

```
public/assets/images/<category>/<word>.png
```

The `--check` command accepts `.png`, `.jpg`, `.webp`, or `.svg`.

When you have an image API, set `IMAGE_PROVIDER=http` and fill `IMAGE_URL`, `IMAGE_API_KEY`, `IMAGE_MODEL`, and the response settings. The default request body is OpenAI-like:

```json
{"prompt":"{{prompt}}","model":"{{model}}","size":"{{size}}","n":1,"seed":{{seed}}}
```

The default response path is `data[0].b64_json`. If your API returns a URL, set `IMAGE_RESPONSE_ENCODING=url` and `IMAGE_RESPONSE_PATH` accordingly. If it returns binary image bytes, set `IMAGE_RESPONSE_TYPE=binary`.

If your provider accepts a reference image, point `IMAGE_REFERENCE` at the approved style reference and add `"reference":"{{reference}}"` to `IMAGE_BODY`. The tool sends it as a data URL. This is the most reliable way to keep the style consistent across 176 images.

## Animations

Animations are optional. Use them only for words where motion is clearer than a still: verbs, actions, machines with a moving part.

```bash
.venv/bin/python -m assetgen animations --provider manual
```

The tool expects a still image at `public/assets/images/<category>/<word>.*` and sends it as a data URL in the default body:

```json
{"prompt":"{{prompt}}","image":"{{image}}","model":"{{model}}"}
```

Adjust `ANIMATION_BODY` and the response settings for your API. The mock provider writes an animated SVG placeholder; it does not need a still.

## Do not generate grids for final assets

A grid looks cheaper: one call for 8–16 objects. For final cards it usually costs more than it saves.

- A 1024×1024 image split 4×4 gives ~256×256 per card — too soft for a tablet.
- AI grids are not aligned; objects cross cell boundaries and need manual cropping.
- The background is continuous, so every crop needs cleanup.
- The model may blend neighbours or add extra objects — exactly the visual conflicts we are avoiding.
- One bad cell means re-rolling the whole grid.

Use a grid only for a **style sheet** (a tractor, an apple, a T-shirt, a cat) to choose palette and lighting. Use individual images for production, with the same style prompt, reference, model, and seed. For review, compose already-generated individual images into a contact sheet after the fact; that saves no generation cost but loses no quality.

## Checks

```bash
.venv/bin/python -m assetgen check
```

`--check` verifies that every expected file exists and is non-empty. It does not judge quality; use `style/style-guide.md` for that.

## Adding a category or word

1. Copy `asset-manifest.example.json` to a new file, or write YAML with the same shape.
2. Set `category.id`, `category.name`, `category.intro`.
3. Add words with all required fields.
4. Run `assetgen images --provider manual` to inspect the prompts.
5. Generate the style reference if the category needs a different reference.
6. Generate images, audio, and animations.
7. Review with the checklist.

Keep `subject` literal and visual. Do not write abstract adjectives or verbs; describe the concrete scene.

## Troubleshooting

- **401/403** — check `TTS_API_KEY` / `IMAGE_API_KEY` and the auth header/scheme.
- **Response path not found** — the error lists the top-level keys. Update `*_RESPONSE_PATH` or inspect the provider response.
- **No image provider** — use `manual` and generate the prompts by hand.
- **No source image for an animation** — generate the image first, or place it at `images/<category>/<word>.png`.
- **Duration is null** — `ffprobe` is missing or the audio file is invalid. The asset still exists; install `ffmpeg` for duration checks.
- **Placeholder SVGs look wrong** — they are intentionally placeholders. The emoji font varies by system; the final images come from the real provider.

## Development

```bash
.venv/bin/python -m pytest -q
.venv/bin/ruff check assetgen tests
.venv/bin/ruff format --check assetgen tests
```

The tests cover prompt construction, manifest validation, the full mock pipeline, idempotency, manual mode, the style reference, and the HTTP TTS/image/animation paths with `respx`.

## Security and scope

- `.env` is git-ignored. Do not commit credentials.
- These are build-time tools. The game ships static assets and never calls an LLM or MCP at runtime.
- No personal data is sent. The prompts contain only the public word list and art direction.
