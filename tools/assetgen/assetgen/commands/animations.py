from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import click

from assetgen.commands.common import load_previous_manifest, merge_entries
from assetgen.config import env
from assetgen.files import (
    exists,
    format_bytes,
    read_json,
    relative_path,
    sha256_bytes,
    sha256_text,
    to_data_url,
    utc_now,
    write_bytes,
    write_json,
    write_text,
)
from assetgen.manifest import AssetManifest, Word, load_manifest
from assetgen.prompts import build_animation_prompt, load_style
from assetgen.providers.animations import generate_animation


def run_animations(
    *,
    manifest_path: Path,
    out_root: Path,
    prompts_root: Path,
    style_dir: Path,
    tool_dir: Path,
    provider: str | None,
    model: str | None,
    fmt: str | None,
    ids: list[str] | None,
    force: bool,
    dry_run: bool,
    check: bool,
    print_prompts: bool,
    concurrency: int,
    prune: bool,
) -> int:
    provider = provider or env("ANIMATION_PROVIDER", "mock") or "mock"
    model = model if model is not None else (env("ANIMATION_MODEL", "") or "")
    if provider == "mock":
        model = model or "mock"
        fmt = fmt or "svg"
    else:
        fmt = fmt or env("ANIMATION_FORMAT", "mp4") or "mp4"

    manifest = load_manifest(manifest_path)
    style = load_style(style_dir)
    all_prompts: list[tuple[Word, str]] = [
        (
            word,
            build_animation_prompt(
                style=style.style,
                negative=style.negative,
                subject=word.subject,
                animation=word.animation or "",
                visual_conflicts=word.visual_conflicts,
            ),
        )
        for word in manifest.words
        if word.animation
    ]
    if not all_prompts:
        click.echo("[animations] No words have an animation prompt.")
        return 0

    if print_prompts:
        for word, prompt in all_prompts:
            click.echo(f"## {word.label}\n\n{prompt}\n")
        return 0

    selected = (
        [
            (word, prompt)
            for word, prompt in all_prompts
            if any(item_id == word.id or item_id.startswith(f"{word.id}-") for item_id in ids)
        ]
        if ids
        else all_prompts
    )
    if not selected:
        click.echo("[animations] No words matched.")
        return 0

    if not dry_run and not check:
        write_prompt_files(
            manifest=manifest,
            all_prompts=all_prompts,
            prompts_root=prompts_root,
        )

    if dry_run:
        for word, prompt in selected:
            click.echo(
                f"[animations] {word.id} -> animations/{manifest.category.id}/{word.id}.{fmt}",
            )
            click.echo(prompt)
            click.echo("---")
        return 0

    manifest_file = out_root / "animations" / "animations-manifest.json"
    _previous_data, previous = load_previous_manifest(manifest_file)

    if check:
        missing = 0
        for word, _prompt in selected:
            entry = previous.get(word.id)
            if not entry:
                click.echo(f"[animations] MISSING (not generated): {word.id}")
                missing += 1
                continue
            candidate = (
                entry.get("expectedFile")
                if entry.get("status") == "prompt-only"
                else entry.get("file")
            )
            if not candidate or not animation_exists(out_root, candidate):
                click.echo(f"[animations] MISSING file: {candidate or word.id}")
                missing += 1
        click.echo(f"[animations] Checked {len(selected)} animations, {missing} missing.")
        return 1 if missing else 0

    def process(pair: tuple[Word, str]) -> tuple[str, str, dict[str, Any] | str]:
        word, prompt = pair
        source_image = find_source_image(out_root, manifest.category.id, word.id)
        source_hash = sha256_bytes(source_image.read_bytes()) if source_image else "no-source"
        item_hash = sha256_text("|".join([prompt, provider, model, fmt, source_hash]))
        previous_entry = previous.get(word.id)
        if (
            not force
            and previous_entry
            and previous_entry.get("hash") == item_hash
            and previous_entry.get("status") != "prompt-only"
            and previous_entry.get("file")
            and exists(out_root / previous_entry["file"])
        ):
            return ("skipped", word.id, previous_entry)

        try:
            image_data_url = to_data_url(source_image) if source_image else None
            if provider == "http" and not image_data_url:
                raise ValueError(
                    "No still image found. Generate the image first, or put it at "
                    f"images/{manifest.category.id}/{word.id}.png.",
                )
            result = generate_animation(
                prompt=prompt,
                image_data_url=image_data_url,
                model=model,
                fmt=fmt,
                word=word,
                category=manifest.category,
                provider=provider,
            )
            prompt_file = prompts_root / manifest.category.id / f"{word.id}-animation.txt"
            expected_file = f"animations/{manifest.category.id}/{word.id}.{fmt}"
            base_entry = {
                "id": word.id,
                "label": word.label,
                "promptFile": relative_path(tool_dir, prompt_file),
                "expectedFile": expected_file,
                "sourceImage": relative_path(out_root, source_image) if source_image else None,
                "hash": item_hash,
                "provider": result.provider,
                "model": result.model,
                "status": "prompt-only" if result.prompt_only else "generated",
            }
            if result.prompt_only:
                return ("generated", word.id, base_entry)
            if result.data is None or result.ext is None:
                raise ValueError("Animation provider returned no animation data.")
            file = out_root / "animations" / manifest.category.id / f"{word.id}.{result.ext}"
            write_bytes(file, result.data)
            entry = {
                **base_entry,
                "file": relative_path(out_root, file),
                "bytes": len(result.data),
            }
            return ("generated", word.id, entry)
        except Exception as exc:
            return ("failed", word.id, str(exc))

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as executor:
        results = list(executor.map(process, selected))

    current: dict[str, dict[str, Any]] = {}
    generated = 0
    skipped = 0
    failed = 0
    for status, item_id, payload in results:
        if status == "generated" and isinstance(payload, dict):
            current[item_id] = payload
            generated += 1
            if payload["status"] == "prompt-only":
                click.echo(f"[animations] {item_id} -> prompt only ({payload['promptFile']})")
            else:
                click.echo(
                    f"[animations] {item_id} -> {payload['file']} "
                    f"({format_bytes(payload['bytes'])})",
                )
        elif status == "skipped" and isinstance(payload, dict):
            current[item_id] = payload
            skipped += 1
        else:
            failed += 1
            click.echo(f"[animations] FAILED {item_id}: {payload}", err=True)

    merged = merge_entries(
        previous,
        current,
        prune=prune,
        current_ids={word.id for word, _prompt in selected},
    )
    write_json(
        manifest_file,
        {
            "generatedAt": utc_now(),
            "category": manifest.category.id,
            "provider": provider,
            "model": model,
            "format": fmt,
            "items": merged,
        },
    )
    click.echo(
        f"[animations] Done: {generated} generated, {skipped} skipped, {failed} failed. "
        f"Manifest: {manifest_file}",
    )
    return 1 if failed else 0


def write_prompt_files(
    *,
    manifest: AssetManifest,
    all_prompts: list[tuple[Word, str]],
    prompts_root: Path,
) -> None:
    category_dir = prompts_root / manifest.category.id
    for word, prompt in all_prompts:
        write_text(category_dir / f"{word.id}-animation.txt", f"{prompt}\n")

    lines = [
        f"# {manifest.category.name} — animation prompts",
        "",
        "Use the same style reference image as the still illustrations.",
        "Animations are optional; use them only for words that need motion.",
        "",
    ]
    for word, prompt in all_prompts:
        lines.extend(
            [
                f"### {word.label}",
                "",
                f"- ID: `{word.id}`",
                f"- Expected file: `animations/{manifest.category.id}/{word.id}.mp4`",
                "",
                "```text",
                prompt,
                "```",
                "",
            ],
        )
    write_text(category_dir / "animations.md", "\n".join(lines) + "\n")


def find_source_image(out_root: Path, category_id: str, word_id: str) -> Path | None:
    images_manifest = out_root / "images" / "images-manifest.json"
    if images_manifest.is_file():
        manifest = read_json(images_manifest)
        for entry in manifest.get("items", []):
            if entry.get("id") == word_id and entry.get("file"):
                file = out_root / entry["file"]
                if file.is_file():
                    return file
    base = out_root / "images" / category_id / word_id
    for extension in ("svg", "png", "jpg", "webp"):
        file = base.with_suffix(f".{extension}")
        if file.is_file():
            return file
    return None


def animation_exists(out_root: Path, relative_file: str) -> bool:
    direct = out_root / relative_file
    if direct.is_file():
        return True
    for extension in ("mp4", "webm", "gif", "svg"):
        if (direct.parent / f"{direct.stem}.{extension}").is_file():
            return True
    return False
