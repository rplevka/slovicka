from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GeneratedAsset:
    data: bytes | None = None
    ext: str | None = None
    content_type: str = ""
    provider: str = ""
    model: str = ""
    voice: str | None = None
    prompt_only: bool = False
