from __future__ import annotations

from xml.sax.saxutils import escape

from assetgen.config import env, env_int, require_env
from assetgen.http import ext_from_content_type, ext_from_format, request_with_retry
from assetgen.providers.base import GeneratedAsset

AZURE_FORMATS = {
    "mp3": "audio-24khz-48kbitrate-mono-mp3",
    "wav": "riff-24khz-16bit-mono-pcm",
    "ogg": "ogg-24khz-16bit-mono-opus",
}
ATTRIBUTE_ESCAPES = {'"': "&quot;"}


def synthesize_azure(
    *,
    text: str,
    voice: str | None,
    model: str | None,
    fmt: str | None,
) -> GeneratedAsset:
    url = require_env("TTS_URL")
    api_key = require_env("TTS_API_KEY")
    resolved_voice = voice or env("TTS_VOICE", "cs-CZ-VlastaNeural") or "cs-CZ-VlastaNeural"
    resolved_format = fmt or env("TTS_FORMAT", "mp3") or "mp3"
    output_format = env("AZURE_OUTPUT_FORMAT") or AZURE_FORMATS.get(
        resolved_format,
        AZURE_FORMATS["mp3"],
    )

    # cs-CZ-VlastaNeural -> cs-CZ; en-US-LunaNeural -> en-US
    locale = "-".join(resolved_voice.split("-")[:2]) if resolved_voice.count("-") >= 2 else "cs-CZ"
    safe_locale = escape(locale, ATTRIBUTE_ESCAPES)
    safe_voice = escape(resolved_voice, ATTRIBUTE_ESCAPES)

    silences = []
    for silence_type, env_name, default_ms in (
        ("Leading", "TTS_LEADING_SILENCE_MS", 0),
        ("Tailing", "TTS_TRAILING_SILENCE_MS", 0),
        ("Sentenceboundary", "TTS_SENTENCE_SILENCE_MS", 120),
    ):
        value = env_int(env_name, default_ms)
        if value >= 0:
            silences.append(f'<mstts:silence type="{silence_type}" value="{value}ms"/>')

    rate = env("TTS_RATE", "+12%")
    pitch = env("TTS_PITCH", "+2%")
    prosody_attrs = ""
    if rate:
        prosody_attrs += f' rate="{escape(rate, ATTRIBUTE_ESCAPES)}"'
    if pitch:
        prosody_attrs += f' pitch="{escape(pitch, ATTRIBUTE_ESCAPES)}"'
    spoken = escape(text)
    if prosody_attrs:
        spoken = f"<prosody{prosody_attrs}>{spoken}</prosody>"

    ssml = (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
        'xmlns:mstts="https://www.w3.org/2001/mstts" '
        f'xml:lang="{safe_locale}">'
        f'<voice name="{safe_voice}" xml:lang="{safe_locale}">'
        f"{''.join(silences)}{spoken}"
        "</voice>"
        "</speak>"
    )

    response = request_with_retry(
        env("TTS_METHOD", "POST") or "POST",
        url,
        headers={
            "Ocp-Apim-Subscription-Key": api_key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": output_format,
            "User-Agent": "slovicka-assetgen",
        },
        body=ssml,
        timeout_ms=env_int("TTS_TIMEOUT_MS", 120000),
        retries=5,
    )

    content_type = response.headers.get("content-type", "audio/mpeg")
    return GeneratedAsset(
        data=response.content,
        ext=ext_from_content_type(content_type, ext_from_format(resolved_format, "mp3")),
        content_type=content_type,
        provider="azure",
        model=model or "",
        voice=resolved_voice,
    )
