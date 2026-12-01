# Artwork preview

A small Python container serves the generated artwork and the interactive reference approval page directly from the workspace, without rebuilding the game image.

- URL: <http://nas.lan:8090/> (or <http://192.168.1.211:8090/>)
- Approval page: <http://nas.lan:8090/references.html>
- Host directory: `/mnt/nas/appdata/opencode/workspace/slovicka/.art-preview`
- Server: `scripts/art-preview-server.py` (Python 3.13, no extra packages)
- Container: `slovicka-art-preview`
- Compose file: `compose.art-preview.yaml`

## Static gallery

The landing page shows the current modern set next to the previous vintage set, with download links for both. Only `.art-preview/` is mounted into the container at `/data`; the rest of the workspace, including `.env` files, is not exposed. The server script is mounted read-only at `/app/scripts`.

To refresh the page after generating new images, rebuild the modern/vintage WebP copies in `.art-preview/` and reload the browser. The game itself is separate at <http://nas.lan:8082/>.

## Interactive approval page

`references.html` lists the candidate references for each machine. It is a LAN-only tool with no account system: anyone who can reach the port sees the same gallery and can vote.

- **Draft votes** are kept in the browser's `localStorage` as you click. A reload keeps the draft.
- **Select** one candidate per machine; clicking a different candidate on the same machine replaces that machine's vote. A vote can also be cleared per machine, or all votes cleared at once.
- **Save choices** sends the current draft to the server, which writes `.art-preview/votes.json`. Saving again overwrites the file with the latest choices, and each save appends a line to `.art-preview/votes-history.jsonl`.
- **Custom URL**: each machine has a form that downloads an http(s) image through the server into `.art-preview/references/custom/` and selects it. Only JPEG, PNG, WebP and GIF up to 15 MB are accepted.
- **File upload**: each machine also has a file picker that posts the image bytes directly to the server and saves them in the same custom folder. This is the way to use an image that exists only in the chat or on the local device.
- **Copy summary** copies a plain-text list of the current choices for pasting into chat.

The server exposes `GET /api/votes`, `POST /api/votes`, `POST /api/custom` and `GET /api/health` in addition to the static files. Votes and custom images are ordinary files under `.art-preview/`; back them up or edit them there if needed.

## Czech voice bake-off

`tts.html` compares Czech TTS samples on the same real app line. Each sample has a 1–5 star rating and an optional note; **Save ratings** writes `.art-preview/tts-votes.json` and appends each save to `tts-votes-history.jsonl`. Draft ratings stay in the browser's `localStorage`.

The first set compares six Czech voices on `eleven_v4`, then Anna and Petr on `eleven_multilingual_v2`, `eleven_v3` and (Anna only) `eleven_flash_v2_5`. The MP3 files live in `.art-preview/tts/`. The server exposes `GET /api/tts-votes` and `POST /api/tts-votes` for this page, separate from the artwork votes.

## Word candidates

`words.html` is the review page for new topics. It shows the full Czech clues, fact and correction for each candidate word, plus a note and an image idea. Each word can be marked **keep / improve / replace / drop**, rated 1–5 for wording, and given a note or a replacement word. **Uložit hlasování** writes `.art-preview/word-votes.json` and appends each save to `word-votes-history.jsonl`.

The tracked source is one file per topic in `docs/word-candidates/<topic>.json`, plus `docs/word-candidates/roadmap.json` for the planned topics. Run:

```bash
python3 scripts/build-word-candidates.py
```

to merge them into `.art-preview/word-candidates.json`. A topic with no source file appears in the page as “waiting” with no words. The server exposes `GET /api/word-votes` and `POST /api/word-votes` for this page.

## Topic image cards

Once a topic's words are settled, its generated cards are reviewed in a topic-specific page. The first one is `doprava-images.html`; it reads the same `word-candidates.json` and expects full images at `.art-preview/<topic>/<word>.webp` and thumbnails at `.art-preview/<topic>/thumbs/<word>.webp`. Each card can be marked **keep / improve / regenerate / drop**, rated 1–5, and given a note. **Uložit hlasování** writes `.art-preview/image-votes.json` and appends to `image-votes-history.jsonl`.

The server exposes `GET /api/image-votes` and `POST /api/image-votes` for this page.

### Image version history

Each image card has a version carousel: arrows, a horizontal thumbnail strip, and a “Hlasujete pro: vN” label. The selected version is what a vote records; the vote payload carries `version` and `image`, so a previous version can be approved instead of the current one.

Build or refresh the history after adding backups:

```bash
tools/assetgen/.venv/bin/python scripts/build-image-history.py --topic doprava
```

The script scans `.art-preview/<topic>/fallbacks/<word>-*.webp`, removes duplicates by content hash, orders the versions oldest-to-newest, generates fallback thumbnails under `fallbacks/thumbs/`, and writes `.art-preview/<topic>/history.json`. The current image is always the last entry.

The Farma finals gallery (`finals.html`) uses the same carousel. Its history is built with:

```bash
tools/assetgen/.venv/bin/python scripts/build-image-history.py --topic finals
```

and its cards come from `.art-preview/finals/cards.json`. Farma votes are stored under the `farma` topic; the server merges image votes per topic, so the Farma and Doprava galleries do not overwrite each other.
