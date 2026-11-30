from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import click

from assetgen.commands.common import (
    AssetItem,
    build_tts_items,
    check_entries,
    load_previous_manifest,
    merge_entries,
)
from assetgen.config import env, env_bool, env_int
from assetgen.files import (
    audio_duration,
    exists,
    format_bytes,
    relative_path,
    sha256_text,
    trim_audio_silence,
    utc_now,
    write_bytes,
    write_json,
    write_text,
)
from assetgen.manifest import load_manifest
from assetgen.providers.tts import synthesize


def run_tts(
    *,
    manifest_path: Path,
    out_root: Path,
    provider: str | None,
    voice: str | None,
    model: str | None,
    fmt: str | None,
    only: list[str],
    ids: list[str] | None,
    force: bool,
    dry_run: bool,
    check: bool,
    transcripts: bool,
    concurrency: int,
    prune: bool,
) -> int:
    provider = provider or env("TTS_PROVIDER", "mock") or "mock"
    if provider == "elevenlabs":
        voice = voice if voice is not None else (env("ELEVENLABS_VOICE_ID", "") or "")
        model = (
            model if model is not None else (env("ELEVENLABS_MODEL", "eleven_v4") or "eleven_v4")
        )
    else:
        voice = voice if voice is not None else (env("TTS_VOICE", "") or "")
        model = model if model is not None else (env("TTS_MODEL", "") or "")
    if provider == "mock":
        voice = voice or "mock"
        model = model or "mock"
        fmt = fmt or "wav"
    else:
        fmt = fmt or env("TTS_FORMAT", "mp3") or "mp3"

    manifest = load_manifest(manifest_path)
    items = build_tts_items(manifest, only, ids)
    if not items:
        click.echo("[tts] No items matched.")
        return 0

    manifest_file = out_root / "audio" / "tts-manifest.json"
    _previous_data, previous = load_previous_manifest(manifest_file)

    if check:
        return check_entries(
            out_root=out_root,
            items=items,
            previous=previous,
            label="tts",
        )

    if dry_run:
        for item in items:
            click.echo(
                f"[tts] {item.id} -> audio/{item.rel_dir}/{item.file_name}.{fmt} :: {item.text}",
            )
        return 0

    azure_signature = "|".join(
        [
            env("AZURE_OUTPUT_FORMAT", "") or "",
            env("TTS_RATE", "") or "",
            env("TTS_PITCH", "") or "",
            env("TTS_SENTENCE_SILENCE_MS", "") or "",
            env("TTS_LEADING_SILENCE_MS", "") or "",
            env("TTS_TRAILING_SILENCE_MS", "") or "",
            env("TTS_TRIM_SILENCE", "") or "",
            env("TTS_TRIM_LEADING_MS", "") or "",
            env("TTS_TRIM_TRAILING_MS", "") or "",
            env("TTS_TRIM_THRESHOLD_DB", "") or "",
        ],
    )
    elevenlabs_signature = "|".join(
        [
            env("ELEVENLABS_URL", "") or "",
            env("ELEVENLABS_OUTPUT_FORMAT", "") or "",
            env("ELEVENLABS_LANGUAGE_CODE", "") or "",
            env("ELEVENLABS_STABILITY", "") or "",
            env("ELEVENLABS_SIMILARITY_BOOST", "") or "",
            env("ELEVENLABS_STYLE", "") or "",
            env("ELEVENLABS_USE_SPEAKER_BOOST", "") or "",
            env("ELEVENLABS_SPEED", "") or "",
        ],
    )

    def process(item: AssetItem) -> tuple[str, str, dict[str, Any] | str]:
        hash_parts = [item.text, voice, model, fmt, provider]
        if provider == "azure":
            hash_parts.append(azure_signature)
        elif provider == "elevenlabs":
            hash_parts.append(elevenlabs_signature)
        item_hash = sha256_text("|".join(hash_parts))
        previous_entry = previous.get(item.id)
        if (
            not force
            and previous_entry
            and previous_entry.get("hash") == item_hash
            and previous_entry.get("file")
            and exists(out_root / previous_entry["file"])
        ):
            return ("skipped", item.id, previous_entry)

        try:
            result = synthesize(
                text=item.text,
                voice=voice,
                model=model,
                fmt=fmt,
                provider=provider,
            )
            if result.data is None or result.ext is None:
                raise ValueError("TTS provider returned no audio data.")
            audio_data = result.data
            if provider == "azure" and result.ext == "mp3" and env_bool("TTS_TRIM_SILENCE", True):
                audio_data = trim_audio_silence(
                    audio_data,
                    leading_ms=env_int("TTS_TRIM_LEADING_MS", 50),
                    trailing_ms=env_int("TTS_TRIM_TRAILING_MS", 60),
                    threshold_db=env_int("TTS_TRIM_THRESHOLD_DB", -45),
                )
            file = out_root / "audio" / item.rel_dir / f"{item.file_name}.{result.ext}"
            write_bytes(file, audio_data)
            if transcripts:
                write_text(file.with_suffix(".txt"), f"{item.text}\n")
            entry = {
                "id": item.id,
                "kind": item.kind,
                "text": item.text,
                "file": relative_path(out_root, file),
                "duration": audio_duration(file),
                "hash": item_hash,
                "provider": result.provider,
                "model": result.model,
                "voice": result.voice,
                "format": result.ext,
                "bytes": len(audio_data),
            }
            return ("generated", item.id, entry)
        except Exception as exc:
            return ("failed", item.id, str(exc))

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as executor:
        results = list(executor.map(process, items))

    current: dict[str, dict[str, Any]] = {}
    generated = 0
    skipped = 0
    failed = 0
    for status, item_id, payload in results:
        if status == "generated" and isinstance(payload, dict):
            current[item_id] = payload
            generated += 1
            click.echo(
                f"[tts] {item_id} -> {payload['file']} "
                f"({format_bytes(payload['bytes'])}, {payload['duration'] or '?'}s)",
            )
        elif status == "skipped" and isinstance(payload, dict):
            current[item_id] = payload
            skipped += 1
        else:
            failed += 1
            click.echo(f"[tts] FAILED {item_id}: {payload}", err=True)

    merged = merge_entries(
        previous,
        current,
        prune=prune,
        current_ids={item.id for item in items},
    )
    write_json(
        manifest_file,
        {
            "generatedAt": utc_now(),
            "category": manifest.category.id,
            "provider": provider,
            "voice": voice,
            "model": model,
            "format": fmt,
            "items": merged,
        },
    )

    click.echo(
        f"[tts] Done: {generated} generated, {skipped} skipped, {failed} failed. "
        f"Manifest: {manifest_file}",
    )
    return 1 if failed else 0
