from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import click

from assetgen import __version__
from assetgen.commands.all import run_all
from assetgen.commands.animations import run_animations
from assetgen.commands.common import flatten_ids
from assetgen.commands.images import run_images, run_style_reference
from assetgen.commands.tts import run_tts
from assetgen.config import get_settings


def common_options(fn: Callable[..., Any]) -> Callable[..., Any]:
    fn = click.option(
        "--manifest",
        type=click.Path(path_type=Path, exists=True, dir_okay=False),
        default=None,
        help="Asset manifest (JSON or YAML).",
    )(fn)
    fn = click.option(
        "--out",
        type=click.Path(path_type=Path, file_okay=False),
        default=None,
        help="Output root for public assets.",
    )(fn)
    fn = click.option("--force", is_flag=True, help="Regenerate even if the hash matches.")(fn)
    fn = click.option("--dry-run", is_flag=True, help="Print what would be generated.")(fn)
    fn = click.option("--check", is_flag=True, help="Verify expected files exist.")(fn)
    fn = click.option(
        "--ids",
        multiple=True,
        help="Only these word IDs (comma-separated or repeated).",
    )(fn)
    fn = click.option("--concurrency", type=int, default=2, show_default=True)(fn)
    fn = click.option(
        "--prune",
        is_flag=True,
        help="Drop manifest entries not in this run.",
    )(fn)
    return fn


def style_reference_options(fn: Callable[..., Any]) -> Callable[..., Any]:
    fn = click.option(
        "--manifest",
        type=click.Path(path_type=Path, exists=True, dir_okay=False),
        default=None,
    )(fn)
    fn = click.option(
        "--prompts-out",
        type=click.Path(path_type=Path, file_okay=False),
        default=None,
    )(fn)
    fn = click.option(
        "--style-out",
        type=click.Path(path_type=Path, file_okay=False),
        default=None,
    )(fn)
    fn = click.option("--dry-run", is_flag=True)(fn)
    fn = click.option("--check", is_flag=True)(fn)
    fn = click.option(
        "--provider",
        type=click.Choice(["mock", "manual", "http"]),
        default=None,
    )(fn)
    fn = click.option("--model", default=None)(fn)
    fn = click.option("--size", default=None)(fn)
    fn = click.option("--seed", type=int, default=None)(fn)
    return fn


def _run(fn: Callable[..., int], **kwargs: Any) -> None:
    try:
        code = fn(**kwargs)
    except click.ClickException:
        raise
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc
    if code:
        raise SystemExit(code)


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="assetgen")
def cli() -> None:
    """Generate Slovíčka speech, image, and animation assets."""


@cli.command()
@common_options
@click.option(
    "--provider",
    type=click.Choice(["mock", "http", "azure", "elevenlabs"]),
    default=None,
)
@click.option("--voice", default=None)
@click.option("--model", default=None)
@click.option("--format", "fmt", default=None)
@click.option(
    "--only",
    multiple=True,
    type=click.Choice(["words", "ui", "category"]),
    help="Limit TTS to words, UI lines, or the category intro.",
)
@click.option("--no-transcripts", is_flag=True)
def tts(
    manifest: Path | None,
    out: Path | None,
    force: bool,
    dry_run: bool,
    check: bool,
    ids: tuple[str, ...],
    concurrency: int,
    prune: bool,
    provider: str | None,
    voice: str | None,
    model: str | None,
    fmt: str | None,
    only: tuple[str, ...],
    no_transcripts: bool,
) -> None:
    """Generate Czech speech for descriptions, facts, words, reveals, and UI."""
    settings = get_settings()
    _run(
        run_tts,
        manifest_path=manifest or settings.default_manifest,
        out_root=out or settings.default_out,
        provider=provider,
        voice=voice,
        model=model,
        fmt=fmt,
        only=list(only) or ["words", "ui", "category"],
        ids=flatten_ids(ids),
        force=force,
        dry_run=dry_run,
        check=check,
        transcripts=not no_transcripts,
        concurrency=concurrency,
        prune=prune,
    )


@cli.command()
@common_options
@click.option(
    "--provider",
    type=click.Choice(["mock", "manual", "http"]),
    default=None,
)
@click.option("--model", default=None)
@click.option("--size", default=None)
@click.option("--seed", type=int, default=None)
@click.option("--reference", default=None, help="Approved style reference image.")
@click.option(
    "--prompts-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option(
    "--style-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option("--print-prompts", is_flag=True)
@click.option("--style-reference", is_flag=True)
def images(
    manifest: Path | None,
    out: Path | None,
    force: bool,
    dry_run: bool,
    check: bool,
    ids: tuple[str, ...],
    concurrency: int,
    prune: bool,
    provider: str | None,
    model: str | None,
    size: str | None,
    seed: int | None,
    reference: str | None,
    prompts_out: Path | None,
    style_out: Path | None,
    print_prompts: bool,
    style_reference: bool,
) -> None:
    """Generate illustration assets, or write prompts for manual generation."""
    settings = get_settings()
    _run(
        run_images,
        manifest_path=manifest or settings.default_manifest,
        out_root=out or settings.default_out,
        prompts_root=prompts_out or settings.default_prompts_out,
        style_dir=settings.style_dir,
        style_out=style_out or settings.default_style_out,
        tool_dir=settings.tool_dir,
        provider=provider,
        model=model,
        size=size,
        seed=seed,
        reference=reference,
        ids=flatten_ids(ids),
        force=force,
        dry_run=dry_run,
        check=check,
        print_prompts=print_prompts,
        style_reference=style_reference,
        concurrency=concurrency,
        prune=prune,
    )


@cli.command("style-reference")
@style_reference_options
def style_reference_command(
    manifest: Path | None,
    prompts_out: Path | None,
    style_out: Path | None,
    dry_run: bool,
    check: bool,
    provider: str | None,
    model: str | None,
    size: str | None,
    seed: int | None,
) -> None:
    """Generate the one-shot style reference image."""
    settings = get_settings()
    _run(
        run_style_reference,
        manifest_path=manifest or settings.default_manifest,
        style_dir=settings.style_dir,
        prompts_root=prompts_out or settings.default_prompts_out,
        style_out=style_out or settings.default_style_out,
        provider=provider,
        model=model,
        size=size,
        seed=seed,
        dry_run=dry_run,
        check=check,
    )


@cli.command()
@common_options
@click.option(
    "--provider",
    type=click.Choice(["mock", "manual", "http"]),
    default=None,
)
@click.option("--model", default=None)
@click.option("--format", "fmt", default=None)
@click.option(
    "--prompts-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option("--print-prompts", is_flag=True)
def animations(
    manifest: Path | None,
    out: Path | None,
    force: bool,
    dry_run: bool,
    check: bool,
    ids: tuple[str, ...],
    concurrency: int,
    prune: bool,
    provider: str | None,
    model: str | None,
    fmt: str | None,
    prompts_out: Path | None,
    print_prompts: bool,
) -> None:
    """Generate optional short animations for words that need motion."""
    settings = get_settings()
    _run(
        run_animations,
        manifest_path=manifest or settings.default_manifest,
        out_root=out or settings.default_out,
        prompts_root=prompts_out or settings.default_prompts_out,
        style_dir=settings.style_dir,
        tool_dir=settings.tool_dir,
        provider=provider,
        model=model,
        fmt=fmt,
        ids=flatten_ids(ids),
        force=force,
        dry_run=dry_run,
        check=check,
        print_prompts=print_prompts,
        concurrency=concurrency,
        prune=prune,
    )


@cli.command("all")
@common_options
@click.option(
    "--provider",
    type=click.Choice(["mock", "manual", "http"]),
    default=None,
)
@click.option("--reference", default=None)
@click.option("--skip-tts", is_flag=True)
@click.option("--skip-images", is_flag=True)
@click.option("--skip-animations", is_flag=True)
@click.option(
    "--only",
    multiple=True,
    type=click.Choice(["words", "ui", "category"]),
)
@click.option("--no-transcripts", is_flag=True)
@click.option(
    "--prompts-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option(
    "--style-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
def all_command(
    manifest: Path | None,
    out: Path | None,
    force: bool,
    dry_run: bool,
    check: bool,
    ids: tuple[str, ...],
    concurrency: int,
    prune: bool,
    provider: str | None,
    reference: str | None,
    skip_tts: bool,
    skip_images: bool,
    skip_animations: bool,
    only: tuple[str, ...],
    no_transcripts: bool,
    prompts_out: Path | None,
    style_out: Path | None,
) -> None:
    """Run TTS, images, and animations in sequence."""
    settings = get_settings()
    _run(
        run_all,
        manifest_path=manifest or settings.default_manifest,
        out_root=out or settings.default_out,
        prompts_root=prompts_out or settings.default_prompts_out,
        style_dir=settings.style_dir,
        style_out=style_out or settings.default_style_out,
        tool_dir=settings.tool_dir,
        provider=provider,
        reference=reference,
        ids=flatten_ids(ids),
        force=force,
        dry_run=dry_run,
        check=check,
        only=list(only) or ["words", "ui", "category"],
        transcripts=not no_transcripts,
        concurrency=concurrency,
        prune=prune,
        skip_tts=skip_tts,
        skip_images=skip_images,
        skip_animations=skip_animations,
    )


@cli.command()
@click.option(
    "--manifest",
    type=click.Path(path_type=Path, exists=True, dir_okay=False),
    default=None,
)
@click.option(
    "--out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option(
    "--prompts-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
@click.option(
    "--style-out",
    type=click.Path(path_type=Path, file_okay=False),
    default=None,
)
def check(
    manifest: Path | None,
    out: Path | None,
    prompts_out: Path | None,
    style_out: Path | None,
) -> None:
    """Verify that all expected assets exist."""
    settings = get_settings()
    _run(
        run_all,
        manifest_path=manifest or settings.default_manifest,
        out_root=out or settings.default_out,
        prompts_root=prompts_out or settings.default_prompts_out,
        style_dir=settings.style_dir,
        style_out=style_out or settings.default_style_out,
        tool_dir=settings.tool_dir,
        provider=None,
        reference=None,
        ids=None,
        force=False,
        dry_run=False,
        check=True,
        only=["words", "ui", "category"],
        transcripts=True,
        concurrency=1,
        prune=False,
        skip_tts=False,
        skip_images=False,
        skip_animations=False,
    )


if __name__ == "__main__":
    cli()
