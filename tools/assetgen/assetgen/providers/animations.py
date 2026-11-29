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
from assetgen.mock import mock_animated_svg
from assetgen.prompts import render_json_template
from assetgen.providers.base import GeneratedAsset


def generate_animation(
    *,
    prompt: str,
    image_data_url: str | None,
    model: str | None,
    fmt: str | None,
    word: object | None,
    category: object | None,
    provider: str | None = None,
) -> GeneratedAsset:
    provider = provider or env("ANIMATION_PROVIDER", "mock") or "mock"

    if provider == "mock":
        svg = mock_animated_svg(
            label=getattr(word, "label", "") if word else "?",
            icon=getattr(word, "placeholder_icon", None) if word else None,
            color=getattr(word, "placeholder_color", None) if word else None,
            category_name=getattr(category, "name", "") if category else "",
        )
        return GeneratedAsset(
            data=svg.encode("utf-8"),
            ext="svg",
            content_type="image/svg+xml",
            provider="mock",
            model="mock",
        )

    if provider == "manual":
        return GeneratedAsset(prompt_only=True, provider="manual", model=model or "manual")

    if provider == "http":
        url = require_env("ANIMATION_URL")
        resolved_model = model or env("ANIMATION_MODEL", "") or ""
        resolved_format = fmt or env("ANIMATION_FORMAT", "mp4") or "mp4"
        body_template = (
            env(
                "ANIMATION_BODY",
                '{"prompt":"{{prompt}}","image":"{{image}}","model":"{{model}}"}',
            )
            or '{"prompt":"{{prompt}}","image":"{{image}}","model":"{{model}}"}'
        )
        body = render_json_template(
            body_template,
            {
                "prompt": prompt,
                "image": image_data_url or "",
                "model": resolved_model,
            },
        )
        headers = {
            "content-type": "application/json",
            **auth_headers(
                api_key=env("ANIMATION_API_KEY"),
                auth_header=env("ANIMATION_AUTH_HEADER", "Authorization") or "Authorization",
                auth_scheme=env("ANIMATION_AUTH_SCHEME", "Bearer") or "Bearer",
            ),
            **safe_json_headers(env("ANIMATION_HEADERS")),
        }
        response = request_with_retry(
            env("ANIMATION_METHOD", "POST") or "POST",
            url,
            headers=headers,
            json_body=body,
            timeout_ms=env_int("ANIMATION_TIMEOUT_MS", 180000),
        )
        data, content_type = response_to_bytes(
            response,
            response_type=env("ANIMATION_RESPONSE_TYPE", "json") or "json",
            response_path=env("ANIMATION_RESPONSE_PATH", "data[0].url") or "data[0].url",
            response_encoding=env("ANIMATION_RESPONSE_ENCODING", "url") or "url",
            timeout_ms=env_int("ANIMATION_TIMEOUT_MS", 180000),
        )
        return GeneratedAsset(
            data=data,
            ext=ext_from_content_type(content_type, ext_from_format(resolved_format, "mp4")),
            content_type=content_type,
            provider="http",
            model=resolved_model,
        )

    raise ValueError(f"Unsupported animation provider: {provider}. Use mock, manual, or http.")
