from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    tool_dir: Path
    style_dir: Path
    default_manifest: Path
    default_out: Path
    default_prompts_out: Path
    default_style_out: Path


def get_settings() -> Settings:
    tool_dir = Path(__file__).resolve().parent.parent
    repo_root = tool_dir.parent.parent
    load_dotenv(repo_root / ".env", override=False)
    load_dotenv(tool_dir / ".env", override=False)
    return Settings(
        repo_root=repo_root,
        tool_dir=tool_dir,
        style_dir=tool_dir / "style",
        default_manifest=tool_dir / "asset-manifest.example.json",
        default_out=repo_root / "public" / "assets",
        default_prompts_out=tool_dir / "output" / "prompts",
        default_style_out=tool_dir / "output",
    )


def env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name, "")
    return value if value else default


def require_env(name: str) -> str:
    value = env(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def env_int(name: str, default: int) -> int:
    value = env(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def env_bool(name: str, default: bool = False) -> bool:
    value = env(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def env_float(name: str, default: float | None = None) -> float | None:
    value = env(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def env_json(name: str, default: dict[str, Any] | None = None) -> dict[str, Any]:
    value = env(name)
    if value is None:
        return default or {}
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Environment variable {name} is not valid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"Environment variable {name} must be a JSON object.")
    return parsed
