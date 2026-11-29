from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import subprocess
import unicodedata
import wave
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(read_text(path))


def write_json(path: Path, data: Any) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def write_bytes(path: Path, data: bytes) -> None:
    ensure_dir(path.parent)
    path.write_bytes(data)


def exists(path: Path) -> bool:
    return path.is_file()


def file_size(path: Path) -> int:
    return path.stat().st_size if path.is_file() else 0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return slug or "item"


def relative_path(from_dir: Path, to_path: Path) -> str:
    return Path(os.path.relpath(to_path, from_dir)).as_posix()


def format_bytes(size: int) -> str:
    if not size or size <= 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB"]
    index = min(len(units) - 1, int(size.bit_length() - 1) // 10)
    value = size / (1024**index)
    return f"{value:.0f} {units[index]}" if index == 0 else f"{value:.1f} {units[index]}"


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def to_data_url(path: Path) -> str:
    mime = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".gif": "image/gif",
    }.get(path.suffix.lower(), "application/octet-stream")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def image_dimensions(path: Path) -> tuple[int, int] | None:
    if path.suffix.lower() == ".svg":
        return (1024, 1024)
    try:
        from PIL import Image

        with Image.open(path) as image:
            return image.size
    except Exception:
        return None


def trim_audio_silence(
    data: bytes,
    *,
    leading_ms: int = 50,
    trailing_ms: int = 60,
    threshold_db: int = -45,
) -> bytes:
    """Trim only the leading and trailing silence, keeping internal pauses."""
    if not data:
        return data

    leading = max(0, leading_ms) / 1000
    trailing = max(0, trailing_ms) / 1000
    threshold = max(-80, min(0, threshold_db))
    filters = (
        "silenceremove=start_periods=1:start_duration=0:"
        f"start_threshold={threshold}dB:start_silence={leading:.3f},"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0:"
        f"start_threshold={threshold}dB:start_silence={trailing:.3f},"
        "areverse"
    )
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        "pipe:0",
        "-af",
        filters,
        "-c:a",
        "libmp3lame",
        "-q:a",
        "2",
        "-f",
        "mp3",
        "pipe:1",
    ]
    try:
        result = subprocess.run(command, input=data, capture_output=True, check=False)
    except OSError:
        return data
    if result.returncode != 0 or not result.stdout:
        return data
    return result.stdout


def audio_duration(path: Path) -> float | None:
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=nw=1:nk=1",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            value = float(result.stdout.strip())
            return round(value, 3)
    except OSError, ValueError:
        pass

    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as wav:
                return round(wav.getnframes() / wav.getframerate(), 3)
        except OSError, wave.Error:
            return None
    return None
