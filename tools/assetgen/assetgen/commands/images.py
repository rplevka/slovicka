from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import click

from assetgen.commands.common import load_previous_manifest, merge_entries
from assetgen.config import env, env_int
from assetgen.files import (
    exists,
    format_bytes,
    image_dimensions,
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
from assetgen.prompts import (
    build_image_prompt,
    build_style_reference_prompt,
    load_style,
)
from assetgen.providers.images import generate_image


def run_images(
    *,
    manifest_path: Path,
    out_root: Path,
    prompts_root: Path,
    style_dir: Path,
    style_out: Path,
    tool_dir: Path,
    provider: str | None,
    model: str | None,
    size: str | None,
    seed: int | None,
    reference: str | None,
    ids: list[str] | None,
    force: bool,
    dry_run: bool,
    check: bool,
    print_prompts: bool,
    style_reference: bool,
    concurrency: int,
    prune: bool,
) -> int:
    provider = provider or env("IMAGE_PROVIDER", "mock") or "mock"
    model = model if model is not None else (env("IMAGE_MODEL", "") or "")
    size = size or env("IMAGE_SIZE", "1024x1024") or "1024x1024"
    seed = seed if seed is not None else env_int("IMAGE_SEED", 0)

    manifest = load_manifest(manifest_path)
    style = load_style(style_dir)
    style_hash = sha256_text(f"{style.style}\n{style.negative}")
    style_ref_prompt = build_style_reference_prompt(
        style=style.style,
        negative=style.negative,
        reference_subject=style.reference_subject,
    )
    all_prompts: list[tuple[Word, str]] = [
        (
            word,
            build_image_prompt(
                style=style.style,
                negative=style.negative,
                subject=word.subject,
                composition=word.composition,
                visual_conflicts=word.visual_conflicts,
            ),
        )
        for word in manifest.words
    ]

    if style_reference:
        return run_style_reference(
            manifest_path=manifest_path,
            style_dir=style_dir,
            prompts_root=prompts_root,
            style_out=style_out,
            provider=provider,
            model=model,
            size=size,
            seed=seed,
            dry_run=dry_run,
            check=check,
        )

    if print_prompts:
        click.echo(f"# {manifest.category.name} — image prompts\n")
        click.echo(f"## Style reference\n\n{style_ref_prompt}\n")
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
        click.echo("[images] No words matched.")
        return 0

    if not dry_run and not check:
        write_prompt_files(
            manifest=manifest,
            all_prompts=all_prompts,
            style_dir=style_dir,
            prompts_root=prompts_root,
            style_ref_prompt=style_ref_prompt,
        )

    if dry_run:
        for word, prompt in selected:
            extension = "png" if provider == "manual" else "webp"
            click.echo(f"[images] {word.id} -> images/{manifest.category.id}/{word.id}.{extension}")
            click.echo(prompt)
            click.echo("---")
        return 0

    reference_file: Path | None = None
    reference_data_url: str | None = None
    reference_hash = "no-reference"
    if reference:
        candidate = Path(reference)
        if not candidate.is_absolute():
            from_tool = tool_dir / candidate
            candidate = from_tool if from_tool.is_file() else candidate.resolve()
        if not candidate.is_file():
            raise ValueError(f"Reference image not found: {candidate}")
        reference_file = candidate
        reference_data_url = to_data_url(candidate)
        reference_hash = sha256_bytes(candidate.read_bytes())

    manifest_file = out_root / "images" / "images-manifest.json"
    _previous_data, previous = load_previous_manifest(manifest_file)

    if check:
        missing = 0
        for word, _prompt in selected:
            entry = previous.get(word.id)
            if not entry:
                click.echo(f"[images] MISSING (not generated): {word.id}")
                missing += 1
                continue
            candidate = (
                entry.get("expectedFile")
                if entry.get("status") == "prompt-only"
                else entry.get("file")
            )
            if not candidate or not image_exists(out_root, candidate):
                click.echo(f"[images] MISSING file: {candidate or word.id}")
                missing += 1
        click.echo(f"[images] Checked {len(selected)} words, {missing} missing.")
        return 1 if missing else 0

    def process(pair: tuple[Word, str]) -> tuple[str, str, dict[str, Any] | str]:
        word, prompt = pair
        item_hash = sha256_text(
            "|".join([prompt, provider, model, size, str(seed), style_hash, reference_hash]),
        )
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
            result = generate_image(
                prompt=prompt,
                model=model,
                size=size,
                seed=seed,
                reference_data_url=reference_data_url,
                word=word,
                category=manifest.category,
                provider=provider,
            )
            prompt_file = prompts_root / manifest.category.id / f"{word.id}-image.txt"
            expected_file = f"images/{manifest.category.id}/{word.id}.png"
            base_entry = {
                "id": word.id,
                "label": word.label,
                "promptFile": relative_path(tool_dir, prompt_file),
                "expectedFile": expected_file,
                "hash": item_hash,
                "provider": result.provider,
                "model": result.model,
                "status": "prompt-only" if result.prompt_only else "generated",
            }
            if result.prompt_only:
                return ("generated", word.id, base_entry)
            if result.data is None or result.ext is None:
                raise ValueError("Image provider returned no image data.")
            file = out_root / "images" / manifest.category.id / f"{word.id}.{result.ext}"
            write_bytes(file, result.data)
            dimensions = image_dimensions(file)
            entry = {
                **base_entry,
                "file": relative_path(out_root, file),
                "bytes": len(result.data),
                "width": dimensions[0] if dimensions else None,
                "height": dimensions[1] if dimensions else None,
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
                click.echo(f"[images] {item_id} -> prompt only ({payload['promptFile']})")
            else:
                click.echo(
                    f"[images] {item_id} -> {payload['file']} ({format_bytes(payload['bytes'])})",
                )
        elif status == "skipped" and isinstance(payload, dict):
            current[item_id] = payload
            skipped += 1
        else:
            failed += 1
            click.echo(f"[images] FAILED {item_id}: {payload}", err=True)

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
            "size": size,
            "seed": seed,
            "styleHash": style_hash,
            "reference": (
                relative_path(tool_dir.parent.parent, reference_file) if reference_file else None
            ),
            "referenceHash": reference_hash,
            "items": merged,
        },
    )
    click.echo(
        f"[images] Done: {generated} generated, {skipped} skipped, {failed} failed. "
        f"Manifest: {manifest_file}",
    )
    return 1 if failed else 0


def run_style_reference(
    *,
    manifest_path: Path,
    style_dir: Path,
    prompts_root: Path,
    style_out: Path,
    provider: str | None,
    model: str | None,
    size: str | None,
    seed: int | None,
    dry_run: bool,
    check: bool,
) -> int:
    provider = provider or env("IMAGE_PROVIDER", "mock") or "mock"
    model = model if model is not None else (env("IMAGE_MODEL", "") or "")
    size = size or env("IMAGE_SIZE", "1024x1024") or "1024x1024"
    seed = seed if seed is not None else env_int("IMAGE_SEED", 0)
    manifest = load_manifest(manifest_path)
    style = load_style(style_dir)
    prompt = build_style_reference_prompt(
        style=style.style,
        negative=style.negative,
        reference_subject=style.reference_subject,
    )
    prompt_file = prompts_root / "style-reference.txt"
    manifest_file = style_out / "style-reference.json"

    if dry_run:
        click.echo(prompt)
        return 0

    write_text(prompt_file, f"{prompt}\n")
    click.echo(f"[images] Style reference prompt -> {relative_path(style_dir.parent, prompt_file)}")

    if check:
        if not manifest_file.is_file():
            click.echo("[images] MISSING style reference: not generated")
            return 1
        data = read_json(manifest_file)
        candidate = data.get("file")
        if not candidate or not (style_dir.parent.parent.parent / candidate).is_file():
            click.echo(f"[images] MISSING style reference file: {candidate}")
            return 1
        click.echo(f"[images] Style reference OK: {candidate}")
        return 0

    result = generate_image(
        prompt=prompt,
        model=model,
        size=size,
        seed=seed,
        reference_data_url=None,
        word=None,
        category=manifest.category,
        style_reference=True,
        provider=provider,
    )
    if result.prompt_only:
        write_json(
            manifest_file,
            {
                "generatedAt": utc_now(),
                "provider": result.provider,
                "model": result.model,
                "promptFile": relative_path(style_dir.parent, prompt_file),
                "file": None,
            },
        )
        click.echo("[images] Style reference is prompt-only. Generate it manually.")
        return 0
    if result.data is None or result.ext is None:
        raise ValueError("Image provider returned no style reference data.")
    file = style_out / f"style-reference.{result.ext}"
    write_bytes(file, result.data)
    write_json(
        manifest_file,
        {
            "generatedAt": utc_now(),
            "provider": result.provider,
            "model": result.model,
            "promptFile": relative_path(style_dir.parent, prompt_file),
            "file": relative_path(style_dir.parent.parent.parent, file),
            "bytes": len(result.data),
        },
    )
    click.echo(f"[images] Style reference -> {relative_path(style_dir.parent, file)}")
    return 0


def write_prompt_files(
    *,
    manifest: AssetManifest,
    all_prompts: list[tuple[Word, str]],
    style_dir: Path,
    prompts_root: Path,
    style_ref_prompt: str,
) -> None:
    category_dir = prompts_root / manifest.category.id
    write_text(prompts_root / "style-reference.txt", f"{style_ref_prompt}\n")
    for word, prompt in all_prompts:
        write_text(category_dir / f"{word.id}-image.txt", f"{prompt}\n")

    lines = [
        f"# {manifest.category.name} — image prompts",
        "",
        f"Generated: {utc_now()}",
        "",
        "## How to use",
        "",
        "1. Generate the style reference first: `style-reference.txt`.",
        "2. Keep that image as the visual reference for every word.",
        "3. Use the same style prompt, reference image, model, and seed.",
        "4. Generate one image per word. Do not ask for a grid of final assets.",
        "5. Review each image with `style/style-guide.md`.",
        "",
        f"Style prompt: `{relative_path(prompts_root, style_dir / 'style-prompt.txt')}`",
        f"Negative prompt: `{relative_path(prompts_root, style_dir / 'negative-prompt.txt')}`",
        "Style reference prompt: `style-reference.txt`",
        "",
        "## Words",
        "",
    ]
    for word, prompt in all_prompts:
        lines.extend(
            [
                f"### {word.label}",
                "",
                f"- ID: `{word.id}`",
                f"- Expected file: `images/{manifest.category.id}/{word.id}.png`",
                f"- Visual conflicts: {', '.join(word.visual_conflicts) or 'none'}",
                "",
                "```text",
                prompt,
                "```",
                "",
            ],
        )
    write_text(category_dir / "prompts.md", "\n".join(lines) + "\n")


def image_exists(out_root: Path, relative_file: str) -> bool:
    direct = out_root / relative_file
    if direct.is_file():
        return True
    for extension in ("svg", "png", "jpg", "webp"):
        if (direct.parent / f"{direct.stem}.{extension}").is_file():
            return True
    return False
