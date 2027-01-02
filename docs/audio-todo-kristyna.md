# Audio TODO: ElevenLabs Kristýna

**Status:** 1222 of 1697 audio clips use the temporary Azure **Vlasta** fallback and are marked with a `tbd` field in `public/assets/audio/tts-manifest.json`.

**Pending target:** ElevenLabs Kristýna ddTFUOkzYhNsqPMyUMfA (eleven_v4), MP3 via the ElevenLabs MCP when credits are available. Do not use the direct ElevenLabs API key on the free plan.

## Marked clips by folder

- `categories`: 3
- `doma`: 112
- `doprava`: 112
- `jidlo`: 224
- `obleceni`: 224
- `priroda`: 112
- `protiklady`: 320
- `ui`: 3
- `zemedelske-stroje`: 112

Total TBD clips: **1222**.

Each pending manifest entry contains:

```json
"tbd": "ElevenLabs Kristýna ddTFUOkzYhNsqPMyUMfA (eleven_v4)"
```

## Trace and verify

List all pending IDs:

```bash
python3 -c "import json; d=json.load(open('public/assets/audio/tts-manifest.json')); print('\n'.join(i['id'] for i in d['items'] if i.get('tbd')))"
```

Count pending clips:

```bash
python3 -c "import json; d=json.load(open('public/assets/audio/tts-manifest.json')); print(sum(1 for i in d['items'] if i.get('tbd')))"
```

## Regeneration checklist

1. Regenerate the marked clips with **Kristýna** `ddTFUOkzYhNsqPMyUMfA` on `eleven_v4` through the ElevenLabs MCP (Jídlo waits for the free quota reset on 2027-01-30 unless a paid plan is active).
2. Replace the corresponding MP3 files in `public/assets/audio/`.
3. Update each regenerated manifest entry to `provider: "elevenlabs"`, `voice: "ddTFUOkzYhNsqPMyUMfA"`, `model: "eleven_v4"` and remove its `tbd` field.
4. Refresh `generatedAt`, then run `npm run check:assets`, `npm test`, `npm run build` and redeploy.
