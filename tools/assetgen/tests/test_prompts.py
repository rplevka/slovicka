import json

from assetgen.prompts import (
    build_animation_prompt,
    build_image_prompt,
    build_style_reference_prompt,
    load_style,
    render_json_template,
)


def test_image_prompt_uses_shared_style(settings):
    style = load_style(settings.style_dir)
    prompt = build_image_prompt(
        style=style.style,
        negative=style.negative,
        subject="a red tractor",
        composition="centered",
        visual_conflicts=["pluh", "přívěs"],
    )
    assert style.style in prompt
    assert "SUBJECT: a red tractor" in prompt
    assert "COMPOSITION: centered" in prompt
    assert "pluh, přívěs" in prompt
    assert style.negative in prompt
    assert "\n\n" in prompt


def test_animation_prompt_has_motion_and_rules(settings):
    style = load_style(settings.style_dir)
    prompt = build_animation_prompt(
        style=style.style,
        negative=style.negative,
        subject="a red tractor",
        animation="the tractor idles gently",
        visual_conflicts=["pluh"],
    )
    assert "MOTION: the tractor idles gently" in prompt
    assert "seamless loop" in prompt
    assert "pluh" in prompt


def test_style_reference_prompt(settings):
    style = load_style(settings.style_dir)
    prompt = build_style_reference_prompt(
        style=style.style,
        negative=style.negative,
        reference_subject=style.reference_subject,
    )
    assert "STYLE" not in prompt  # the style block itself does not need a label
    assert style.reference_subject in prompt
    assert "defines the visual style" in prompt


def test_render_json_template_escapes_strings():
    body = render_json_template(
        '{"text":"{{text}}","n":{{n}},"ok":{{ok}}}',
        {"text": 'A "quote"\nand a line', "n": 3, "ok": True},
    )
    assert body == {"text": 'A "quote"\nand a line', "n": 3, "ok": True}
    assert json.dumps(body)
