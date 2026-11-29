from __future__ import annotations

from pathlib import Path

import click

from assetgen.commands.animations import run_animations
from assetgen.commands.common import echo_step
from assetgen.commands.images import run_images
from assetgen.commands.tts import run_tts
from assetgen.config import env


def run_all(
    *,
    manifest_path: Path,
    out_root: Path,
    prompts_root: Path,
    style_dir: Path,
    style_out: Path,
    tool_dir: Path,
    provider: str | None,
    reference: str | None,
    ids: list[str] | None,
    force: bool,
    dry_run: bool,
    check: bool,
    only: list[str],
    transcripts: bool,
    concurrency: int,
    prune: bool,
    skip_tts: bool,
    skip_images: bool,
    skip_animations: bool,
) -> int:
    tts_provider = provider or env("TTS_PROVIDER", "mock") or "mock"
    image_provider = provider or env("IMAGE_PROVIDER", "mock") or "mock"
    animation_provider = provider or env("ANIMATION_PROVIDER", "mock") or "mock"
    if provider == "manual":
        tts_provider = "mock"

    steps = 0
    failures = 0

    if not skip_tts:
        steps += 1
        echo_step("tts")
        code = run_tts(
            manifest_path=manifest_path,
            out_root=out_root,
            provider=tts_provider,
            voice=None,
            model=None,
            fmt=None,
            only=only,
            ids=ids,
            force=force,
            dry_run=dry_run,
            check=check,
            transcripts=transcripts,
            concurrency=concurrency,
            prune=prune,
        )
        if code:
            failures += 1

    if not skip_images:
        steps += 1
        echo_step("images")
        code = run_images(
            manifest_path=manifest_path,
            out_root=out_root,
            prompts_root=prompts_root,
            style_dir=style_dir,
            style_out=style_out,
            tool_dir=tool_dir,
            provider=image_provider,
            model=None,
            size=None,
            seed=None,
            reference=reference,
            ids=ids,
            force=force,
            dry_run=dry_run,
            check=check,
            print_prompts=False,
            style_reference=False,
            concurrency=concurrency,
            prune=prune,
        )
        if code:
            failures += 1

    if not skip_animations:
        steps += 1
        echo_step("animations")
        code = run_animations(
            manifest_path=manifest_path,
            out_root=out_root,
            prompts_root=prompts_root,
            style_dir=style_dir,
            tool_dir=tool_dir,
            provider=animation_provider,
            model=None,
            fmt=None,
            ids=ids,
            force=force,
            dry_run=dry_run,
            check=check,
            print_prompts=False,
            concurrency=concurrency,
            prune=prune,
        )
        if code:
            failures += 1

    click.echo(f"\n[assetgen] Done. {steps - failures}/{steps} steps succeeded.")
    return 1 if failures else 0
