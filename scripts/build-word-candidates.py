#!/usr/bin/env python3
"""Merge tracked word candidates into the local review page's data file.

Each topic lives in docs/word-candidates/<id>.json and has the same shape as a
game category, plus optional review metadata. The roadmap lists the planned
topics; a topic with no file is shown as "waiting" with no words.

The output is .art-preview/word-candidates.json, which the LAN-only gallery
serves. Only .art-preview is mounted into the gallery container.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = ROOT / "docs" / "word-candidates"
ROADMAP = CANDIDATES / "roadmap.json"
OUTPUT = ROOT / ".art-preview" / "word-candidates.json"


def main() -> None:
    roadmap = json.loads(ROADMAP.read_text(encoding="utf-8"))
    topics = []
    drafted = 0
    words = 0
    for entry in roadmap["topics"]:
        topic = dict(entry)
        path = CANDIDATES / f"{topic['id']}.json"
        if path.is_file():
            topic.update(json.loads(path.read_text(encoding="utf-8")))
            drafted += 1
            words += len(topic.get("words", []))
        topic.setdefault("words", [])
        topics.append(topic)

    data = {
        "version": 1,
        "generatedAt": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "note": (
            "Word candidates for native-speaker review. "
            "Each topic file lives in docs/word-candidates/."
        ),
        "topics": topics,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUTPUT} — {drafted} drafted topic(s), {words} word(s)")


if __name__ == "__main__":
    main()
