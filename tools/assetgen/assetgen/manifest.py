from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _validate_id(value: str) -> str:
    if not ID_RE.fullmatch(value):
        raise ValueError(
            f"must be an ASCII slug (lowercase letters, digits, and single hyphens), got {value!r}",
        )
    return value


class Category(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str
    name: str
    intro: str
    icon: str | None = None

    @field_validator("id")
    @classmethod
    def check_id(cls, value: str) -> str:
        return _validate_id(value)


class Word(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str
    label: str
    prompt: str | None = None
    prompt_variants: list[str] = Field(default_factory=list, alias="promptVariants")
    descriptions: list[str] = Field(min_length=2, max_length=3)
    fact: str | None = None
    correct: str | None = None
    reveal: str | None = None
    kind: str | None = None
    lemma: str | None = None
    opposite_id: str | None = Field(default=None, alias="oppositeId")
    subject: str
    composition: str | None = None
    visual_conflicts: list[str] = Field(default_factory=list, alias="visualConflicts")
    animation: str | None = None
    placeholder_icon: str | None = Field(default=None, alias="placeholderIcon")
    placeholder_color: str | None = Field(default=None, alias="placeholderColor")
    word_type: str | None = Field(default=None, alias="type")
    lemma: str | None = None
    grammar: dict[str, Any] | None = None
    difficulty: str | None = None
    depictability: int | None = None
    ambiguity: str | None = None
    review: str | None = None

    @field_validator("id")
    @classmethod
    def check_id(cls, value: str) -> str:
        return _validate_id(value)

    @field_validator("depictability")
    @classmethod
    def check_depictability(cls, value: int | None) -> int | None:
        if value is not None and not 1 <= value <= 5:
            raise ValueError("depictability must be between 1 and 5")
        return value

    @field_validator("review")
    @classmethod
    def check_review(cls, value: str | None) -> str | None:
        allowed = {"draft", "reviewed", "approved"}
        if value is not None and value not in allowed:
            raise ValueError(f"review must be one of {sorted(allowed)}")
        return value

    @model_validator(mode="after")
    def check_prompt_variants(self) -> Word:
        if not self.prompt_variants:
            return self
        if not self.prompt or not self.prompt.strip():
            raise ValueError("promptVariants requires a base prompt")
        variants = [variant.strip() for variant in self.prompt_variants]
        if any(not variant for variant in variants):
            raise ValueError("promptVariants must not contain empty text")
        seen = {self.prompt.strip()}
        for variant in variants:
            if variant in seen:
                raise ValueError(f"duplicate prompt variant: {variant!r}")
            seen.add(variant)
        return self

    @model_validator(mode="after")
    def check_descriptions_do_not_name_target(self) -> Word:
        label = self.label.casefold()
        lemma = (self.lemma or "").casefold()
        if not label and not lemma:
            return self
        for description in self.descriptions:
            lowered = description.casefold()
            if label and label in lowered:
                raise ValueError(
                    f"description must not contain the target label {self.label!r}",
                )
            if lemma and lemma in lowered:
                raise ValueError(
                    f"description must not contain the target lemma {self.lemma!r}",
                )
        return self


class UiLine(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str
    text: str


class AssetManifest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    version: int = 1
    category: Category
    reveal_template: str = Field(
        default="To je ono. Tady je {{label}}.",
        alias="revealTemplate",
    )
    correct_template: str = Field(
        default="To je {{label}}.",
        alias="correctTemplate",
    )
    words: list[Word]
    ui: list[UiLine] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_unique_word_ids(self) -> AssetManifest:
        seen: set[str] = set()
        for word in self.words:
            if word.id in seen:
                raise ValueError(f"duplicate word id: {word.id}")
            seen.add(word.id)
        return self


def load_manifest(path: Path) -> AssetManifest:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    return AssetManifest.model_validate(data)
