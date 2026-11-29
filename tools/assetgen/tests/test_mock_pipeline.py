import json
from xml.etree import ElementTree

from click.testing import CliRunner

from assetgen.cli import cli
from assetgen.mock import mock_image_svg


def invoke(runner: CliRunner, args: list[str]):
    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    return result


def test_mock_image_does_not_show_target_label():
    svg = mock_image_svg(
        label="traktor",
        icon="🚜",
        color="#D95C4A",
        category_name="Zemědělské stroje",
    )
    root = ElementTree.fromstring(svg)
    visible_text = " ".join(
        element.text or "" for element in root.iter() if element.tag.endswith("text")
    ).lower()
    assert "traktor" not in visible_text
    assert "traktor" not in svg.lower()
    assert "zemědělské stroje" in visible_text


def test_mock_pipeline(tmp_path):
    out = tmp_path / "assets"
    prompts = tmp_path / "prompts"
    style = tmp_path / "style"
    runner = CliRunner()

    invoke(
        runner,
        ["images", "--provider", "mock", "--out", str(out), "--prompts-out", str(prompts)],
    )
    invoke(runner, ["tts", "--provider", "mock", "--out", str(out)])
    invoke(
        runner,
        [
            "animations",
            "--provider",
            "mock",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
        ],
    )

    assert len(list((out / "audio").rglob("*.wav"))) == 68
    assert len(list((out / "images").rglob("*.svg"))) == 8
    assert len(list((out / "animations").rglob("*.svg"))) == 8

    audio_manifest = json.loads((out / "audio" / "tts-manifest.json").read_text())
    image_manifest = json.loads((out / "images" / "images-manifest.json").read_text())
    animation_manifest = json.loads((out / "animations" / "animations-manifest.json").read_text())
    assert len(audio_manifest["items"]) == 68
    assert len(image_manifest["items"]) == 8
    assert len(animation_manifest["items"]) == 8

    prompt_text = (prompts / "zemedelske-stroje" / "traktor-image.txt").read_text()
    assert "SUBJECT: a red Czech farm tractor" in prompt_text
    assert "MUST NOT CONTAIN:" in prompt_text
    assert (prompts / "zemedelske-stroje" / "prompts.md").is_file()

    result = invoke(
        runner,
        [
            "check",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
            "--style-out",
            str(style),
        ],
    )
    assert "0 missing" in result.output

    result = invoke(
        runner,
        [
            "all",
            "--provider",
            "mock",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
            "--style-out",
            str(style),
        ],
    )
    assert "0 generated" in result.output
    assert "skipped" in result.output


def test_ids_filter(tmp_path):
    out = tmp_path / "assets"
    prompts = tmp_path / "prompts"
    runner = CliRunner()

    invoke(
        runner,
        [
            "images",
            "--provider",
            "mock",
            "--ids",
            "traktor",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
        ],
    )
    invoke(runner, ["tts", "--provider", "mock", "--ids", "traktor", "--out", str(out)])
    invoke(
        runner,
        [
            "animations",
            "--provider",
            "mock",
            "--ids",
            "traktor",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
        ],
    )

    assert len(list((out / "images").rglob("*.svg"))) == 1
    assert len(list((out / "audio").rglob("*.wav"))) == 6
    assert len(list((out / "animations").rglob("*.svg"))) == 1

    invoke(
        runner,
        ["images", "--check", "--ids", "traktor", "--out", str(out)],
    )
    invoke(
        runner,
        ["animations", "--check", "--ids", "traktor", "--out", str(out)],
    )
    invoke(
        runner,
        ["tts", "--check", "--ids", "traktor", "--out", str(out)],
    )


def test_manual_images_write_prompts_and_fail_check(tmp_path):
    out = tmp_path / "assets"
    prompts = tmp_path / "prompts"
    runner = CliRunner()

    invoke(
        runner,
        [
            "images",
            "--provider",
            "manual",
            "--out",
            str(out),
            "--prompts-out",
            str(prompts),
        ],
    )
    manifest = json.loads((out / "images" / "images-manifest.json").read_text())
    assert len(manifest["items"]) == 8
    assert all(item["status"] == "prompt-only" for item in manifest["items"])
    assert (prompts / "zemedelske-stroje" / "traktor-image.txt").is_file()

    result = runner.invoke(
        cli,
        ["images", "--provider", "manual", "--check", "--out", str(out)],
    )
    assert result.exit_code == 1
    assert "MISSING file" in result.output


def test_style_reference_mock(tmp_path):
    prompts = tmp_path / "prompts"
    style = tmp_path / "style"
    runner = CliRunner()

    invoke(
        runner,
        [
            "style-reference",
            "--provider",
            "mock",
            "--prompts-out",
            str(prompts),
            "--style-out",
            str(style),
        ],
    )
    assert (prompts / "style-reference.txt").is_file()
    assert (style / "style-reference.svg").is_file()
    assert (style / "style-reference.json").is_file()

    result = invoke(
        runner,
        [
            "style-reference",
            "--check",
            "--prompts-out",
            str(prompts),
            "--style-out",
            str(style),
        ],
    )
    assert "Style reference OK" in result.output
