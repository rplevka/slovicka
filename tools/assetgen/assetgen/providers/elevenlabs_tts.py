from __future__ import annotations

from urllib.parse import urlencode

from assetgen.config import env, env_bool, env_float, env_int, require_env
from assetgen.http import ext_from_content_type, ext_from_format, request_with_retry
from assetgen.providers.base import GeneratedAsset

DEFAULT_BASE_URL = "https://api.elevenlabs.io/v1"
# ElevenLabs output format names, keyed by the toolkit's simple format names.
OUTPUT_FORMATS = {
    "mp3": "mp3_44100_128",
    "wav": "wav_44100",
    "ogg": "opus_48000_128",
}


def synthesize_elevenlabs(
    *,
    text: str,
    voice: str | None,
    model: str | None,
    fmt: str | None,
) -> GeneratedAsset:
    api_key = require_env("ELEVENLABS_API_KEY")
    resolved_voice = voice or env("ELEVENLABS_VOICE_ID", "") or ""
    if not resolved_voice:
        raise ValueError(
            "Missing ElevenLabs voice: pass --voice or set ELEVENLABS_VOICE_ID.",
        )
    resolved_model = model or env("ELEVENLABS_MODEL", "eleven_v4") or "eleven_v4"
    resolved_format = env("ELEVENLABS_OUTPUT_FORMAT") or OUTPUT_FORMATS.get(
        fmt or "mp3",
        OUTPUT_FORMATS["mp3"],
    )
    base_url = (env("ELEVENLABS_URL", DEFAULT_BASE_URL) or DEFAULT_BASE_URL).rstrip("/")
    query = urlencode({"output_format": resolved_format})
    url = f"{base_url}/text-to-speech/{resolved_voice}?{query}"

    body: dict[str, object] = {
        "text": text,
        "model_id": resolved_model,
    }
    language = env("ELEVENLABS_LANGUAGE_CODE", "cs")
    if language:
        body["language_code"] = language

    settings: dict[str, object] = {}
    stability = env_float("ELEVENLABS_STABILITY", 0.5)
    if stability is not None:
        settings["stability"] = stability
    similarity = env_float("ELEVENLABS_SIMILARITY_BOOST", 0.75)
    if similarity is not None:
        settings["similarity_boost"] = similarity
    style = env_float("ELEVENLABS_STYLE")
    if style is not None:
        settings["style"] = style
    speed = env_float("ELEVENLABS_SPEED")
    if speed is not None:
        settings["speed"] = speed
    settings["use_speaker_boost"] = env_bool("ELEVENLABS_USE_SPEAKER_BOOST", True)
    body["voice_settings"] = settings

    response = request_with_retry(
        "POST",
        url,
        headers={
            "xi-api-key": api_key,
            "accept": "audio/mpeg",
            "content-type": "application/json",
        },
        json_body=body,
        timeout_ms=env_int("ELEVENLABS_TIMEOUT_MS", 120000),
        retries=5,
    )

    content_type = response.headers.get("content-type", "audio/mpeg")
    return GeneratedAsset(
        data=response.content,
        ext=ext_from_content_type(content_type, ext_from_format(fmt or "mp3", "mp3")),
        content_type=content_type,
        provider="elevenlabs",
        model=resolved_model,
        voice=resolved_voice,
    )
