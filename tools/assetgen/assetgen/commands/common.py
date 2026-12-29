from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import click

from assetgen.files import exists, read_json
from assetgen.manifest import AssetManifest, Category, UiLine, Word
from assetgen.prompts import render_template


@dataclass(frozen=True)
class AssetItem:
    id: str
    kind: str
    text: str
    rel_dir: str
    file_name: str
    word_id: str | None = None


def flatten_ids(ids: Iterable[str] | None) -> list[str] | None:
    if not ids:
        return None
    result: list[str] = []
    for value in ids:
        result.extend(part.strip() for part in str(value).split(",") if part.strip())
    return result or None


def build_tts_items(
    manifest: AssetManifest,
    only: list[str],
    ids: list[str] | None,
) -> list[AssetItem]:
    id_set = set(ids) if ids else None
    items: list[AssetItem] = []

    if "category" in only and _category_selected(manifest.category, id_set):
        items.append(
            AssetItem(
                id=f"{manifest.category.id}-intro",
                kind="category",
                text=manifest.category.intro,
                rel_dir="categories",
                file_name=f"{manifest.category.id}-intro",
            ),
        )

    if "words" in only:
        for word in manifest.words:
            if not _word_selected(word, id_set):
                continue
            if word.prompt:
                items.append(
                    AssetItem(
                        id=f"{word.id}-prompt",
                        kind="word",
                        text=word.prompt,
                        rel_dir=manifest.category.id,
                        file_name=f"{word.id}-prompt",
                        word_id=word.id,
                    ),
                )
                for variant_index, variant in enumerate(word.prompt_variants, start=2):
                    items.append(
                        AssetItem(
                            id=f"{word.id}-prompt-{variant_index}",
                            kind="word",
                            text=variant,
                            rel_dir=manifest.category.id,
                            file_name=f"{word.id}-prompt-{variant_index}",
                            word_id=word.id,
                        ),
                    )
            for description_index, description in enumerate(word.descriptions, start=1):
                items.append(
                    AssetItem(
                        id=f"{word.id}-desc-{description_index}",
                        kind="word",
                        text=description,
                        rel_dir=manifest.category.id,
                        file_name=f"{word.id}-desc-{description_index}",
                        word_id=word.id,
                    ),
                )
            if word.fact:
                items.append(
                    AssetItem(
                        id=f"{word.id}-fact",
                        kind="word",
                        text=word.fact,
                        rel_dir=manifest.category.id,
                        file_name=f"{word.id}-fact",
                        word_id=word.id,
                    ),
                )
            items.extend(
                [
                    AssetItem(
                        id=f"{word.id}-correct",
                        kind="word",
                        text=word.correct
                        or render_template(
                            manifest.correct_template,
                            {"label": word.label},
                        ),
                        rel_dir=manifest.category.id,
                        file_name=f"{word.id}-correct",
                        word_id=word.id,
                    ),
                    AssetItem(
                        id=f"{word.id}-reveal",
                        kind="word",
                        text=word.reveal
                        or render_template(
                            manifest.reveal_template,
                            {"label": word.label},
                        ),
                        rel_dir=manifest.category.id,
                        file_name=f"{word.id}-reveal",
                        word_id=word.id,
                    ),
                ],
            )

    if "ui" in only:
        for ui in manifest.ui:
            if not _ui_selected(ui, id_set):
                continue
            items.append(
                AssetItem(
                    id=f"ui-{ui.id}",
                    kind="ui",
                    text=ui.text,
                    rel_dir="ui",
                    file_name=ui.id,
                ),
            )

    return items


def load_previous_manifest(path: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    if path.is_file():
        data = read_json(path)
    else:
        data = {"items": []}
    items = data.get("items", [])
    return data, {item["id"]: item for item in items if isinstance(item, dict) and "id" in item}


def merge_entries(
    previous: dict[str, dict[str, Any]],
    current: dict[str, dict[str, Any]],
    *,
    prune: bool,
    current_ids: set[str],
) -> list[dict[str, Any]]:
    merged = dict(previous)
    merged.update(current)
    if prune:
        for item_id in list(merged):
            if item_id not in current_ids:
                del merged[item_id]
    return sorted(merged.values(), key=lambda entry: entry.get("id", ""))


def check_entries(
    *,
    out_root: Path,
    items: list[AssetItem],
    previous: dict[str, dict[str, Any]],
    label: str,
) -> int:
    missing = 0
    for item in items:
        entry = previous.get(item.id)
        if not entry:
            click.echo(f"[{label}] MISSING (not generated): {item.id}")
            missing += 1
            continue
        candidate = (
            entry.get("expectedFile") if entry.get("status") == "prompt-only" else entry.get("file")
        )
        if not candidate or not exists(out_root / candidate):
            click.echo(f"[{label}] MISSING file: {candidate or item.id}")
            missing += 1
    click.echo(f"[{label}] Checked {len(items)} items, {missing} missing.")
    return 1 if missing else 0


def echo_step(label: str) -> None:
    click.echo(f"\n=== {label} ===")


def _category_selected(category: Category, id_set: set[str] | None) -> bool:
    if id_set is None:
        return True
    return category.id in id_set or f"{category.id}-intro" in id_set


def _word_selected(word: Word, id_set: set[str] | None) -> bool:
    if id_set is None:
        return True
    if word.id in id_set:
        return True
    return any(item_id.startswith(f"{word.id}-") for item_id in id_set)


def _ui_selected(ui: UiLine, id_set: set[str] | None) -> bool:
    if id_set is None:
        return True
    return ui.id in id_set or f"ui-{ui.id}" in id_set
