from __future__ import annotations

import base64
import json
import re
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential


class RetryableHTTPError(Exception):
    """HTTP 429 or 5xx: safe to retry."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


def _retry_wait(retry_state) -> float:
    outcome = retry_state.outcome
    error = outcome.exception() if outcome is not None else None
    if isinstance(error, RetryableHTTPError) and error.retry_after is not None:
        return min(max(error.retry_after + 1, 1.0), 60.0)
    return wait_exponential(multiplier=1, min=1, max=8)(retry_state)


def request_with_retry(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    body: bytes | str | None = None,
    timeout_ms: int = 60000,
    retries: int = 3,
) -> httpx.Response:
    if json_body is not None and body is not None:
        raise ValueError("Pass either json_body or body, not both.")
    content = body.encode("utf-8") if isinstance(body, str) else body

    @retry(
        retry=retry_if_exception_type((httpx.RequestError, RetryableHTTPError)),
        stop=stop_after_attempt(retries + 1),
        wait=_retry_wait,
        reraise=True,
    )
    def _do() -> httpx.Response:
        with httpx.Client(
            timeout=httpx.Timeout(timeout_ms / 1000),
            follow_redirects=True,
        ) as client:
            response = client.request(
                method,
                url,
                headers=headers,
                json=json_body,
                content=content,
            )
        if response.status_code == 429 or response.status_code >= 500:
            text = response.text[:500]
            retry_after = None
            header = response.headers.get("retry-after")
            if header:
                try:
                    retry_after = float(header)
                except ValueError:
                    retry_after = None
            if retry_after is None:
                match = re.search(r"retry after (\d+(?:\.\d+)?) seconds", text, re.IGNORECASE)
                if match:
                    retry_after = float(match.group(1))
            raise RetryableHTTPError(
                f"HTTP {response.status_code} {response.reason_phrase}: {text}",
                retry_after=retry_after,
            )
        response.raise_for_status()
        return response

    return _do()


def auth_headers(
    *,
    api_key: str | None,
    auth_header: str = "Authorization",
    auth_scheme: str = "Bearer",
) -> dict[str, str]:
    if not api_key:
        return {}
    scheme = f"{auth_scheme} " if auth_scheme and auth_scheme.lower() != "none" else ""
    return {auth_header: f"{scheme}{api_key}"}


def safe_json_headers(value: str | None) -> dict[str, str]:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in headers: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("Headers must be a JSON object.")
    return {str(key): str(item) for key, item in parsed.items()}


def get_path(value: Any, path: str | None) -> Any:
    if not path:
        return value
    current = value
    for part in re.sub(r"\[(\d+)\]", r".\1", path).split("."):
        if not part:
            continue
        if isinstance(current, dict):
            current = current.get(part)
        elif isinstance(current, list):
            index = int(part) if part.isdigit() else -1
            current = current[index] if 0 <= index < len(current) else None
        else:
            return None
        if current is None:
            return None
    return current


def response_to_bytes(
    response: httpx.Response,
    *,
    response_type: str = "binary",
    response_path: str | None = None,
    response_encoding: str = "base64",
    timeout_ms: int = 60000,
) -> tuple[bytes, str]:
    content_type = response.headers.get("content-type", "")
    is_binary = (
        response_type == "binary"
        or content_type.startswith("audio/")
        or content_type.startswith("image/")
        or content_type.startswith("video/")
        or content_type == "application/octet-stream"
    )
    if is_binary:
        return response.content, content_type

    data = response.json()
    value = get_path(data, response_path)
    if value is None:
        keys = ", ".join(data.keys()) if isinstance(data, dict) else type(data).__name__
        raise ValueError(f"Response path {response_path!r} not found. Top-level keys: {keys}")

    if response_encoding == "base64":
        encoded = str(value)
        encoded = re.sub(r"^data:[^;]+;base64,", "", encoded)
        return base64.b64decode(encoded), content_type

    if response_encoding == "url":
        result = request_with_retry("GET", str(value), timeout_ms=timeout_ms)
        return result.content, result.headers.get("content-type", content_type)

    if response_encoding == "raw":
        return str(value).encode("utf-8"), content_type

    raise ValueError(f"Unknown response_encoding: {response_encoding}")


def ext_from_content_type(content_type: str | None, fallback: str = "bin") -> str:
    media_type = (content_type or "").split(";")[0].strip().lower()
    mapping = {
        "image/png": "png",
        "image/jpeg": "jpg",
        "image/jpg": "jpg",
        "image/webp": "webp",
        "image/gif": "gif",
        "image/svg+xml": "svg",
        "audio/mpeg": "mp3",
        "audio/mp3": "mp3",
        "audio/wav": "wav",
        "audio/x-wav": "wav",
        "audio/ogg": "ogg",
        "video/mp4": "mp4",
        "video/webm": "webm",
    }
    return mapping.get(media_type, fallback)


def ext_from_format(fmt: str | None, fallback: str = "bin") -> str:
    value = (fmt or "").lower().lstrip(".")
    if value == "jpeg":
        return "jpg"
    if value in {"png", "jpg", "webp", "gif", "svg", "mp3", "wav", "ogg", "mp4", "webm"}:
        return value
    return fallback
