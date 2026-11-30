from __future__ import annotations

from assetgen.config import env, env_int, require_env
from assetgen.http import (
    auth_headers,
    ext_from_content_type,
    ext_from_format,
    request_with_retry,
    response_to_bytes,
    safe_json_headers,
)
from assetgen.mock import mock_wav
from assetgen.prompts import render_json_template
from assetgen.providers.azure_tts import synthesize_azure
from assetgen.providers.base import GeneratedAsset
from assetgen.providers.elevenlabs_tts import synthesize_elevenlabs


def synthesize(
    *,
    text: str,
    voice: str | None,
    model: str | None,
    fmt: str | None,
    provider: str | None = None,
) -> GeneratedAsset:
    provider = provider or env("TTS_PROVIDER", "mock") or "mock"

    if provider == "mock":
        return GeneratedAsset(
            data=mock_wav(text),
            ext="wav",
            content_type="audio/wav",
            provider="mock",
            model="mock",
            voice=voice or "mock",
        )

    if provider == "azure":
        return synthesize_azure(text=text, voice=voice, model=model, fmt=fmt)

    if provider == "elevenlabs":
        return synthesize_elevenlabs(text=text, voice=voice, model=model, fmt=fmt)

    if provider == "http":
        url = require_env("TTS_URL")
        resolved_voice = voice or env("TTS_VOICE", "") or ""
        resolved_model = model or env("TTS_MODEL", "") or ""
        resolved_format = fmt or env("TTS_FORMAT", "mp3") or "mp3"
        body_template = (
            env(
                "TTS_BODY",
                '{"text":"{{text}}","voice":"{{voice}}","model":"{{model}}","format":"{{format}}"}',
            )
            or '{"text":"{{text}}","voice":"{{voice}}","model":"{{model}}","format":"{{format}}"}'
        )
        body = render_json_template(
            body_template,
            {
                "text": text,
                "voice": resolved_voice,
                "model": resolved_model,
                "format": resolved_format,
            },
        )
        headers = {
            "content-type": "application/json",
            **auth_headers(
                api_key=env("TTS_API_KEY"),
                auth_header=env("TTS_AUTH_HEADER", "Authorization") or "Authorization",
                auth_scheme=env("TTS_AUTH_SCHEME", "Bearer") or "Bearer",
            ),
            **safe_json_headers(env("TTS_HEADERS")),
        }
        response = request_with_retry(
            env("TTS_METHOD", "POST") or "POST",
            url,
            headers=headers,
            json_body=body,
            timeout_ms=env_int("TTS_TIMEOUT_MS", 60000),
        )
        data, content_type = response_to_bytes(
            response,
            response_type=env("TTS_RESPONSE_TYPE", "binary") or "binary",
            response_path=env("TTS_RESPONSE_PATH"),
            response_encoding=env("TTS_RESPONSE_ENCODING", "base64") or "base64",
            timeout_ms=env_int("TTS_TIMEOUT_MS", 60000),
        )
        return GeneratedAsset(
            data=data,
            ext=ext_from_content_type(content_type, ext_from_format(resolved_format, "mp3")),
            content_type=content_type,
            provider="http",
            model=resolved_model,
            voice=resolved_voice,
        )

    raise ValueError(f"Unsupported TTS provider: {provider}. Use mock, http, azure or elevenlabs.")
