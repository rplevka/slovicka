from __future__ import annotations

from assetgen.config import env, env_int, require_env
from assetgen.http import (
    auth_headers,
    ext_from_content_type,
    request_with_retry,
    response_to_bytes,
    safe_json_headers,
)
from assetgen.mock import mock_image_svg, mock_style_reference_svg
from assetgen.prompts import render_json_template
from assetgen.providers.base import GeneratedAsset


def generate_image(
    *,
    prompt: str,
    model: str | None,
    size: str | None,
    seed: int | None,
    reference_data_url: str | None,
    word: object | None,
    category: object | None,
    style_reference: bool = False,
    provider: str | None = None,
) -> GeneratedAsset:
    provider = provider or env("IMAGE_PROVIDER", "mock") or "mock"

    if provider == "mock":
        if style_reference:
            svg = mock_style_reference_svg(
                category_name=getattr(category, "name", "") if category else "",
            )
        else:
            svg = mock_image_svg(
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
        url = require_env("IMAGE_URL")
        resolved_model = model or env("IMAGE_MODEL", "") or ""
        resolved_size = size or env("IMAGE_SIZE", "1024x1024") or "1024x1024"
        resolved_seed = seed if seed is not None else env_int("IMAGE_SEED", 0)
        body_template = (
            env(
                "IMAGE_BODY",
                '{"prompt":"{{prompt}}","model":"{{model}}","size":"{{size}}","n":1,"seed":{{seed}}}',
            )
            or '{"prompt":"{{prompt}}","model":"{{model}}","size":"{{size}}","n":1,"seed":{{seed}}}'
        )
        body = render_json_template(
            body_template,
            {
                "prompt": prompt,
                "model": resolved_model,
                "size": resolved_size,
                "seed": resolved_seed,
                "reference": reference_data_url or "",
            },
        )
        headers = {
            "content-type": "application/json",
            **auth_headers(
                api_key=env("IMAGE_API_KEY"),
                auth_header=env("IMAGE_AUTH_HEADER", "Authorization") or "Authorization",
                auth_scheme=env("IMAGE_AUTH_SCHEME", "Bearer") or "Bearer",
            ),
            **safe_json_headers(env("IMAGE_HEADERS")),
        }
        response = request_with_retry(
            env("IMAGE_METHOD", "POST") or "POST",
            url,
            headers=headers,
            json_body=body,
            timeout_ms=env_int("IMAGE_TIMEOUT_MS", 120000),
        )
        data, content_type = response_to_bytes(
            response,
            response_type=env("IMAGE_RESPONSE_TYPE", "json") or "json",
            response_path=env("IMAGE_RESPONSE_PATH", "data[0].b64_json") or "data[0].b64_json",
            response_encoding=env("IMAGE_RESPONSE_ENCODING", "base64") or "base64",
            timeout_ms=env_int("IMAGE_TIMEOUT_MS", 120000),
        )
        return GeneratedAsset(
            data=data,
            ext=ext_from_content_type(content_type, "png"),
            content_type=content_type,
            provider="http",
            model=resolved_model,
        )

    raise ValueError(f"Unsupported image provider: {provider}. Use mock, manual, or http.")
