#!/usr/bin/env python3
"""Serve the artwork preview and collect reference votes.

The server only exposes the gallery directory. Votes are written to
<root>/votes.json, custom reference images to <root>/references/custom/.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

MAX_JSON_BYTES = 2 * 1024 * 1024
MAX_IMAGE_BYTES = 15 * 1024 * 1024
MACHINE_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
USER_AGENT = "SlovickaArtPreview/1.0"


def utc_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def atomic_write(path: Path, data: bytes) -> None:
    temp = path.with_name(f".{path.name}.tmp-{secrets.token_hex(4)}")
    temp.write_bytes(data)
    os.replace(temp, path)


def read_votes(root: Path) -> dict[str, Any]:
    path = root / "votes.json"
    if not path.is_file():
        return {"votes": {}, "updatedAt": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"votes": {}, "updatedAt": None}
    except (OSError, json.JSONDecodeError):
        return {"votes": {}, "updatedAt": None}


def read_tts_votes(root: Path) -> dict[str, Any]:
    path = root / "tts-votes.json"
    if not path.is_file():
        return {"ratings": {}, "updatedAt": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"ratings": {}, "updatedAt": None}
    except (OSError, json.JSONDecodeError):
        return {"ratings": {}, "updatedAt": None}


def read_word_votes(root: Path) -> dict[str, Any]:
    path = root / "word-votes.json"
    if not path.is_file():
        return {"votes": {}, "updatedAt": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"votes": {}, "updatedAt": None}
    except (OSError, json.JSONDecodeError):
        return {"votes": {}, "updatedAt": None}


def read_image_votes(root: Path) -> dict[str, Any]:
    path = root / "image-votes.json"
    if not path.is_file():
        return {"votes": {}, "updatedAt": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"votes": {}, "updatedAt": None}
    except (OSError, json.JSONDecodeError):
        return {"votes": {}, "updatedAt": None}


class GalleryHandler(SimpleHTTPRequestHandler):
    server_version = "SlovickaArtPreview/1.0"

    def __init__(self, *args: Any, directory: str, **kwargs: Any) -> None:
        self.root = Path(directory).resolve()
        super().__init__(*args, directory=str(self.root), **kwargs)

    def end_headers(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path.endswith((".html", ".json")) or path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/votes":
            self.send_json(HTTPStatus.OK, read_votes(self.root))
            return
        if path == "/api/tts-votes":
            self.send_json(HTTPStatus.OK, read_tts_votes(self.root))
            return
        if path == "/api/word-votes":
            self.send_json(HTTPStatus.OK, read_word_votes(self.root))
            return
        if path == "/api/image-votes":
            self.send_json(HTTPStatus.OK, read_image_votes(self.root))
            return
        if path == "/api/health":
            self.send_json(HTTPStatus.OK, {"ok": True, "time": utc_now()})
            return
        super().do_GET()

    def do_POST(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/votes":
            self.handle_votes()
            return
        if path == "/api/tts-votes":
            self.handle_tts_votes()
            return
        if path == "/api/word-votes":
            self.handle_word_votes()
            return
        if path == "/api/image-votes":
            self.handle_image_votes()
            return
        if path == "/api/custom":
            self.handle_custom()
            return
        if path == "/api/custom-file":
            self.handle_custom_file()
            return
        self.send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "not found"})

    def read_json_body(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid length"})
            return None
        if length <= 0 or length > MAX_JSON_BYTES:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid body size"})
            return None
        try:
            payload = json.loads(self.rfile.read(length))
        except (ValueError, json.JSONDecodeError):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid JSON"})
            return None
        if not isinstance(payload, dict):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "JSON object required"})
            return None
        return payload

    def send_json(self, status: HTTPStatus, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_votes(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            return
        votes = payload.get("votes", {})
        if not isinstance(votes, dict) or len(votes) > 64:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid votes"})
            return
        for machine, vote in votes.items():
            if not isinstance(machine, str) or not MACHINE_RE.fullmatch(machine):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid machine"})
                return
            if not isinstance(vote, dict) or vote.get("type") not in {"candidate", "custom"}:
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid vote"})
                return
        stored = {"votes": votes, "updatedAt": utc_now(), "source": "art-preview"}
        atomic_write(self.root / "votes.json", json.dumps(stored, ensure_ascii=False, indent=2).encode())
        with (self.root / "votes-history.jsonl").open("a", encoding="utf-8") as history:
            history.write(json.dumps(stored, ensure_ascii=False) + "\n")
        self.send_json(HTTPStatus.OK, {"ok": True, "savedAt": stored["updatedAt"], "count": len(votes)})

    def handle_tts_votes(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            return
        ratings = payload.get("ratings", {})
        if not isinstance(ratings, dict) or len(ratings) > 128:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid ratings"})
            return
        clean: dict[str, dict[str, Any]] = {}
        for sample, rating in ratings.items():
            if not isinstance(sample, str) or not MACHINE_RE.fullmatch(sample):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid sample"})
                return
            if not isinstance(rating, dict):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid rating"})
                return
            score = rating.get("score")
            if not isinstance(score, int) or score < 0 or score > 5:
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "score must be 0-5"})
                return
            note = rating.get("note", "")
            if not isinstance(note, str):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid note"})
                return
            clean[sample] = {"score": score, "note": note[:500]}
        stored = {"ratings": clean, "updatedAt": utc_now(), "source": "tts-preview"}
        atomic_write(
            self.root / "tts-votes.json",
            json.dumps(stored, ensure_ascii=False, indent=2).encode(),
        )
        with (self.root / "tts-votes-history.jsonl").open("a", encoding="utf-8") as history:
            history.write(json.dumps(stored, ensure_ascii=False) + "\n")
        self.send_json(HTTPStatus.OK, {"ok": True, "savedAt": stored["updatedAt"], "count": len(clean)})

    def handle_word_votes(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            return
        votes = payload.get("votes", {})
        if not isinstance(votes, dict) or len(votes) > 32:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid votes"})
            return
        clean: dict[str, dict[str, Any]] = {}
        for topic, topic_votes in votes.items():
            if not isinstance(topic, str) or not MACHINE_RE.fullmatch(topic):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid topic"})
                return
            if not isinstance(topic_votes, dict) or len(topic_votes) > 64:
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid word votes"})
                return
            clean_topic: dict[str, dict[str, Any]] = {}
            for word, vote in topic_votes.items():
                if not isinstance(word, str) or not MACHINE_RE.fullmatch(word):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid word"})
                    return
                if not isinstance(vote, dict) or vote.get("status") not in {
                    "keep",
                    "improve",
                    "replace",
                    "drop",
                }:
                    self.send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"ok": False, "error": "invalid status"},
                    )
                    return
                score = vote.get("score")
                if not isinstance(score, int) or score < 0 or score > 5:
                    self.send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"ok": False, "error": "score must be 0-5"},
                    )
                    return
                note = vote.get("note", "")
                replacement = vote.get("replacement", "")
                if not isinstance(note, str) or not isinstance(replacement, str):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid text"})
                    return
                clean_topic[word] = {
                    "status": vote["status"],
                    "score": score,
                    "note": note[:500],
                    "replacement": replacement[:120],
                }
            clean[topic] = clean_topic
        stored = {"votes": clean, "updatedAt": utc_now(), "source": "word-preview"}
        atomic_write(
            self.root / "word-votes.json",
            json.dumps(stored, ensure_ascii=False, indent=2).encode(),
        )
        with (self.root / "word-votes-history.jsonl").open("a", encoding="utf-8") as history:
            history.write(json.dumps(stored, ensure_ascii=False) + "\n")
        self.send_json(HTTPStatus.OK, {"ok": True, "savedAt": stored["updatedAt"], "count": len(clean)})

    def handle_image_votes(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            return
        votes = payload.get("votes", {})
        if not isinstance(votes, dict) or len(votes) > 32:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid votes"})
            return
        clean: dict[str, dict[str, Any]] = {}
        for topic, topic_votes in votes.items():
            if not isinstance(topic, str) or not MACHINE_RE.fullmatch(topic):
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid topic"})
                return
            if not isinstance(topic_votes, dict) or len(topic_votes) > 64:
                self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid image votes"})
                return
            clean_topic: dict[str, dict[str, Any]] = {}
            for word, vote in topic_votes.items():
                if not isinstance(word, str) or not MACHINE_RE.fullmatch(word):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid word"})
                    return
                if not isinstance(vote, dict) or vote.get("status") not in {
                    "keep",
                    "improve",
                    "regenerate",
                    "drop",
                }:
                    self.send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"ok": False, "error": "invalid status"},
                    )
                    return
                score = vote.get("score")
                if not isinstance(score, int) or score < 0 or score > 5:
                    self.send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"ok": False, "error": "score must be 0-5"},
                    )
                    return
                note = vote.get("note", "")
                version = vote.get("version", "")
                image = vote.get("image", "")
                if not isinstance(note, str) or not isinstance(version, str) or not isinstance(image, str):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid text"})
                    return
                clean_topic[word] = {
                    "status": vote["status"],
                    "score": score,
                    "note": note[:500],
                    "version": version[:32],
                    "image": image[:300],
                }
            clean[topic] = clean_topic
        existing = read_image_votes(self.root).get("votes", {})
        if not isinstance(existing, dict):
            existing = {}
        merged = {**existing, **clean}
        stored = {"votes": merged, "updatedAt": utc_now(), "source": "image-preview"}
        atomic_write(
            self.root / "image-votes.json",
            json.dumps(stored, ensure_ascii=False, indent=2).encode(),
        )
        with (self.root / "image-votes-history.jsonl").open("a", encoding="utf-8") as history:
            history.write(json.dumps(stored, ensure_ascii=False) + "\n")
        self.send_json(HTTPStatus.OK, {"ok": True, "savedAt": stored["updatedAt"], "count": len(merged)})

    def handle_custom_file(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        machine = (query.get("machine") or [""])[0]
        label = (query.get("label") or ["custom reference"])[0][:160]
        if not MACHINE_RE.fullmatch(machine):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid machine"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_IMAGE_BYTES:
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid body size"})
            return
        content_type = self.headers.get("Content-Type", "").split(";")[0].strip().lower()
        ext = IMAGE_TYPES.get(content_type)
        if ext is None:
            self.send_json(
                HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                {"ok": False, "error": f"unsupported content type: {content_type}"},
            )
            return
        data = self.rfile.read(length)
        if len(data) > MAX_IMAGE_BYTES:
            self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"ok": False, "error": "image too large"})
            return
        if content_type == "image/jpeg" and not data.startswith(b"\xff\xd8\xff"):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "not a JPEG"})
            return
        if content_type == "image/png" and not data.startswith(b"\x89PNG\r\n\x1a\n"):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "not a PNG"})
            return
        if content_type == "image/webp" and not (data[:4] == b"RIFF" and data[8:12] == b"WEBP"):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "not a WebP"})
            return
        if content_type == "image/gif" and not data.startswith((b"GIF87a", b"GIF89a")):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "not a GIF"})
            return

        folder = self.root / "references" / "custom"
        folder.mkdir(parents=True, exist_ok=True)
        filename = f"{machine}-{int(time.time())}-{secrets.token_hex(4)}{ext}"
        target = folder / filename
        atomic_write(target, data)
        self.send_json(
            HTTPStatus.OK,
            {
                "ok": True,
                "machine": machine,
                "file": f"references/custom/{filename}",
                "source": "uploaded file",
                "label": label,
            },
        )

    def handle_custom(self) -> None:
        payload = self.read_json_body()
        if payload is None:
            return
        machine = payload.get("machine")
        url = payload.get("url")
        label = payload.get("label") or "custom reference"
        if not isinstance(machine, str) or not MACHINE_RE.fullmatch(machine):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "invalid machine"})
            return
        if not isinstance(url, str) or not url.startswith(("http://", "https://")):
            self.send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "http(s) URL required"})
            return
        if not isinstance(label, str):
            label = "custom reference"
        label = label[:160]
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=25) as response:
                content_type = response.headers.get_content_type().lower()
                ext = IMAGE_TYPES.get(content_type)
                if ext is None:
                    self.send_json(
                        HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                        {"ok": False, "error": f"unsupported content type: {content_type}"},
                    )
                    return
                data = response.read(MAX_IMAGE_BYTES + 1)
                if len(data) > MAX_IMAGE_BYTES:
                    self.send_json(
                        HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                        {"ok": False, "error": "image is larger than 15 MB"},
                    )
                    return
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self.send_json(
                HTTPStatus.BAD_GATEWAY,
                {"ok": False, "error": f"download failed: {exc}"},
            )
            return

        folder = self.root / "references" / "custom"
        folder.mkdir(parents=True, exist_ok=True)
        filename = f"{machine}-{int(time.time())}-{secrets.token_hex(4)}{ext}"
        target = folder / filename
        atomic_write(target, data)
        self.send_json(
            HTTPStatus.OK,
            {
                "ok": True,
                "machine": machine,
                "file": f"references/custom/{filename}",
                "source": url,
                "label": label,
            },
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="/data", help="gallery directory")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--bind", default="0.0.0.0")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise SystemExit(f"gallery root does not exist: {root}")
    (root / "references" / "custom").mkdir(parents=True, exist_ok=True)
    mimetypes.add_type("image/webp", ".webp")
    mimetypes.add_type("video/mp4", ".mp4")
    server = ThreadingHTTPServer(
        (args.bind, args.port),
        lambda *a, **kw: GalleryHandler(*a, directory=str(root), **kw),
    )
    print(f"art preview on http://{args.bind}:{args.port} serving {root}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
