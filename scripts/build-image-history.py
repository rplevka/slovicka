#!/usr/bin/env python3
"""Build the per-card image history for the LAN preview gallery.

Scans .art-preview/<topic>/<word>.webp and its fallbacks/<word>-*.webp backups,
deduplicates identical images, orders them oldest-to-newest, generates thumbnails
for the backups, and writes .art-preview/<topic>/history.json for the carousel.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FALLBACK_SUFFIXES = {".webp"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_thumb(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    image = Image.open(source).convert("RGB")
    image.thumbnail((520, 520), Image.Resampling.LANCZOS)
    image.save(target, "WEBP", quality=82, method=6)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="doprava")
    args = parser.parse_args()

    topic_dir = ROOT / ".art-preview" / args.topic
    if not topic_dir.is_dir():
        raise SystemExit(f"missing topic directory: {topic_dir}")

    fallback_dir = topic_dir / "fallbacks"
    fallback_thumbs = fallback_dir / "thumbs"
    words: dict[str, list[dict[str, object]]] = {}

    for current in sorted(topic_dir.glob("*.webp")):
        word = current.stem
        backups = sorted(
            fallback_dir.glob(f"{word}-*.webp"),
            key=lambda path: path.stat().st_mtime,
        )
        current_hash = digest(current)
        entries: list[Path] = []
        seen: set[str] = {current_hash}
        for backup in backups:
            if backup.stem.endswith("-thumb"):
                continue
            if backup.suffix.lower() not in FALLBACK_SUFFIXES:
                continue
            backup_hash = digest(backup)
            if backup_hash in seen:
                continue
            seen.add(backup_hash)
            entries.append(backup)
        entries.append(current)

        versions = []
        for index, path in enumerate(entries, start=1):
            is_current = path == current
            relative = path.relative_to(topic_dir.parent)
            if is_current:
                thumb_path = path.parent / "thumbs" / f"{word}.webp"
            else:
                thumb_path = fallback_thumbs / f"{path.stem}.webp"
                if not thumb_path.is_file():
                    make_thumb(path, thumb_path)
            thumb = thumb_path.relative_to(topic_dir.parent)
            versions.append(
                {
                    "version": f"v{index}",
                    "file": str(relative).replace("\\", "/"),
                    "thumb": str(thumb).replace("\\", "/"),
                    "current": is_current,
                }
            )
        words[word] = versions

    payload = {
        "generatedAt": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "topic": args.topic,
        "words": words,
    }
    target = topic_dir / "history.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = ", ".join(f"{word}:{len(items)}" for word, items in words.items())
    print(f"wrote {target} — {len(words)} words; {counts}")


if __name__ == "__main__":
    main()
