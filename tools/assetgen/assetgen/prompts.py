from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Style:
    style: str
    negative: str
    reference_subject: str


def load_style(style_dir: Path) -> Style:
    return Style(
        style=(style_dir / "style-prompt.txt").read_text(encoding="utf-8").strip(),
        negative=(style_dir / "negative-prompt.txt").read_text(encoding="utf-8").strip(),
        reference_subject=(style_dir / "style-reference-subject.txt")
        .read_text(encoding="utf-8")
        .strip(),
    )


def join_sections(sections: list[str | None]) -> str:
    return "\n\n".join(
        str(section).strip() for section in sections if section is not None and str(section).strip()
    )


def build_image_prompt(
    *,
    style: str,
    negative: str,
    subject: str,
    composition: str | None,
    visual_conflicts: list[str] | None = None,
) -> str:
    conflicts = visual_conflicts or []
    conflict_line = (
        "Do not include any of these other target words as recognizable objects: "
        + ", ".join(conflicts)
        + "."
        if conflicts
        else None
    )
    return join_sections(
        [
            style,
            f"SUBJECT: {subject}",
            f"COMPOSITION: {composition}" if composition else None,
            conflict_line,
            f"MUST NOT CONTAIN: {negative}.",
        ],
    )


def build_animation_prompt(
    *,
    style: str,
    negative: str,
    subject: str,
    animation: str,
    visual_conflicts: list[str] | None = None,
) -> str:
    conflicts = visual_conflicts or []
    conflict_line = (
        "Do not include any of these other target words as recognizable objects: "
        + ", ".join(conflicts)
        + "."
        if conflicts
        else None
    )
    return join_sections(
        [
            style,
            f"SUBJECT: {subject}",
            f"MOTION: {animation}",
            "ANIMATION RULES: short seamless loop, no camera cuts, no camera shake, "
            "no zoom, no new objects, no text or logos, same lighting and background "
            "as the still image.",
            conflict_line,
            f"MUST NOT CONTAIN: {negative}.",
        ],
    )


def build_style_reference_prompt(
    *,
    style: str,
    negative: str,
    reference_subject: str,
) -> str:
    return join_sections(
        [
            style,
            f"SUBJECT: {reference_subject}",
            "PURPOSE: this single image defines the visual style for all other "
            "illustrations. Use it as the style reference for every image and animation.",
            f"MUST NOT CONTAIN: {negative}.",
        ],
    )


def render_template(template: str, values: dict[str, Any]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            return match.group(0)
        value = values[key]
        return "" if value is None else str(value)

    return re.sub(r"\{\{(\w+)\}\}", replace, template)


def render_json_template(template: str, values: dict[str, Any]) -> dict[str, Any]:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            return match.group(0)
        value = values[key]
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (int, float)):
            return str(value)
        return json.dumps(str(value), ensure_ascii=False)[1:-1]

    rendered = re.sub(r"\{\{(\w+)\}\}", replace, template)
    try:
        return json.loads(rendered)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Request body template is not valid JSON after rendering: {exc}\n{rendered}",
        ) from exc
