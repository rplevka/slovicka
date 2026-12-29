import json

import pytest
import yaml
from pydantic import ValidationError

from assetgen.commands.common import build_tts_items
from assetgen.manifest import load_manifest


def test_example_manifest(manifest_path):
    manifest = load_manifest(manifest_path)
    assert manifest.category.id == "zemedelske-stroje"
    assert len(manifest.words) == 8
    assert manifest.words[0].visual_conflicts
    assert manifest.words[0].placeholder_icon


def test_duplicate_word_id(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["words"].append(dict(data["words"][0]))
    file = tmp_path / "duplicate.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_manifest(file)


def test_invalid_id(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["words"][0]["id"] = "Traktor!"
    file = tmp_path / "invalid.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_manifest(file)


def test_prompt_is_preserved(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["words"][0]["prompt"] = "Kde je traktor?"
    file = tmp_path / "with-prompt.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    manifest = load_manifest(file)
    assert manifest.words[0].prompt == "Kde je traktor?"


def test_prompt_variants_are_preserved_and_generate_tts_items(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    word = data["words"][0]
    word["prompt"] = "Kde je traktor?"
    word["promptVariants"] = ["Který obrázek je traktor?", "Ukaž traktor."]
    file = tmp_path / "with-prompt-variants.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    manifest = load_manifest(file)
    assert manifest.words[0].prompt_variants == [
        "Který obrázek je traktor?",
        "Ukaž traktor.",
    ]
    items = build_tts_items(manifest, ["words"], None)
    by_id = {item.id: item for item in items}
    assert by_id[f"{word['id']}-prompt"].text == "Kde je traktor?"
    assert by_id[f"{word['id']}-prompt-2"].text == "Který obrázek je traktor?"
    assert by_id[f"{word['id']}-prompt-3"].text == "Ukaž traktor."


def test_prompt_variants_must_be_unique_and_non_empty(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    word = data["words"][0]
    word["prompt"] = "Kde je traktor?"
    word["promptVariants"] = ["Kde je traktor?"]
    file = tmp_path / "duplicate-prompt-variant.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError, match="duplicate prompt variant"):
        load_manifest(file)

    word["promptVariants"] = ["   "]
    file = tmp_path / "empty-prompt-variant.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError, match="empty text"):
        load_manifest(file)

    word["prompt"] = ""
    word["promptVariants"] = ["Který obrázek je traktor?"]
    file = tmp_path / "variant-without-prompt.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError, match="requires a base prompt"):
        load_manifest(file)


def test_description_must_not_name_target(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    label = data["words"][0]["label"]
    data["words"][0]["descriptions"][0] = f"Je to {label}."
    file = tmp_path / "spoiler.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError, match="must not contain the target label"):
        load_manifest(file)


def test_description_count_is_two_or_three(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["words"][0]["descriptions"] = data["words"][0]["descriptions"][:1]
    file = tmp_path / "too-few-descriptions.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_manifest(file)


def test_description_must_not_name_lemma(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    word = data["words"][0]
    word["label"] = "velký slon"
    word["lemma"] = "velký"
    word["descriptions"][0] = "Je to velký tvor."
    file = tmp_path / "lemma-spoiler.json"
    file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValidationError, match="target lemma"):
        load_manifest(file)


def test_yaml_manifest(manifest_path, tmp_path):
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    file = tmp_path / "manifest.yaml"
    file.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    manifest = load_manifest(file)
    assert len(manifest.words) == 8
    assert manifest.category.name == "Zemědělské stroje"
