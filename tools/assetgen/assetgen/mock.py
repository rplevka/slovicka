from __future__ import annotations

import html
import io
import math
import struct
import wave

PALETTE = {
    "cream": "#F7F1E7",
    "red": "#D95C4A",
    "green": "#7FAE7A",
    "yellow": "#E6B85C",
    "blue": "#6E9CC4",
    "brown": "#B08968",
    "ink": "#3B342C",
    "muted": "#8A7F70",
}


def mock_wav(text: str) -> bytes:
    sample_rate = 22050
    duration = min(4.0, max(0.8, 0.6 + len(str(text)) * 0.035))
    sample_count = int(sample_rate * duration)
    beep_samples = int(sample_rate * 0.12)

    frames = bytearray()
    for index in range(sample_count):
        value = 0.0
        if index < beep_samples:
            t = index / sample_rate
            attack = min(1.0, index / (sample_rate * 0.01))
            release = min(1.0, (beep_samples - index) / (sample_rate * 0.02))
            value = math.sin(2 * math.pi * 660 * t) * 0.12 * attack * release
        frames.extend(struct.pack("<h", int(value * 32767)))

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(bytes(frames))
    return buffer.getvalue()


def mock_image_svg(
    *,
    label: str,
    icon: str | None,
    color: str | None,
    category_name: str | None,
    style_reference: bool = False,
) -> str:
    safe_label = _xml(label or "?")
    safe_icon = _xml(icon or (label[:1].upper() if label else "?"))
    safe_category = _xml(category_name or "")
    accent = color or PALETTE["red"]
    badge = "STYLE REFERENCE" if style_reference else "PLACEHOLDER"
    hint = (
        "Use this image as the visual reference for every illustration"
        if style_reference
        else "Replace with generated art"
    )
    category_markup = (
        f'<text x="512" y="132" text-anchor="middle" font-size="22" letter-spacing="3" '
        f'fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif">'
        f"{safe_category}</text>"
        if safe_category
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024" role="img" aria-label="{safe_label}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFDF8"/>
      <stop offset="1" stop-color="{PALETTE["cream"]}"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="18" stdDeviation="24" flood-color="#000000" flood-opacity="0.12"/>
    </filter>
  </defs>
  <rect width="1024" height="1024" fill="url(#bg)"/>
  <rect x="64" y="64" width="896" height="896" rx="72" fill="{accent}" opacity="0.13"/>
  <rect x="64" y="64" width="896" height="896" rx="72" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="14 12"/>
  <circle cx="512" cy="448" r="230" fill="{accent}" opacity="0.18"/>
  <text x="512" y="548" text-anchor="middle" font-size="280" font-family="system-ui, 'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif">{safe_icon}</text>
  <text x="512" y="772" text-anchor="middle" font-size="74" font-weight="700" fill="{PALETTE["ink"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{safe_label}</text>
  <text x="512" y="842" text-anchor="middle" font-size="26" letter-spacing="5" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{badge}</text>
  <text x="512" y="892" text-anchor="middle" font-size="22" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{_xml(hint)}</text>
  {category_markup}
</svg>"""


def mock_animated_svg(
    *,
    label: str,
    icon: str | None,
    color: str | None,
    category_name: str | None,
) -> str:
    safe_label = _xml(label or "?")
    safe_icon = _xml(icon or (label[:1].upper() if label else "?"))
    safe_category = _xml(category_name or "")
    accent = color or PALETTE["red"]
    category_markup = (
        f'<text x="512" y="132" text-anchor="middle" font-size="22" letter-spacing="3" '
        f'fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif">'
        f"{safe_category}</text>"
        if safe_category
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024" role="img" aria-label="{safe_label}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFDF8"/>
      <stop offset="1" stop-color="{PALETTE["cream"]}"/>
    </linearGradient>
    <style>
      .bob {{ animation: bob 2.4s ease-in-out infinite; transform-origin: 512px 500px; }}
      @keyframes bob {{
        0%, 100% {{ transform: translateY(0) rotate(0deg); }}
        50% {{ transform: translateY(-18px) rotate(-1.5deg); }}
      }}
    </style>
  </defs>
  <rect width="1024" height="1024" fill="url(#bg)"/>
  <rect x="64" y="64" width="896" height="896" rx="72" fill="{accent}" opacity="0.13"/>
  <rect x="64" y="64" width="896" height="896" rx="72" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="14 12"/>
  <circle cx="512" cy="448" r="230" fill="{accent}" opacity="0.18"/>
  <g class="bob">
    <text x="512" y="548" text-anchor="middle" font-size="280" font-family="system-ui, 'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif">{safe_icon}</text>
  </g>
  <text x="512" y="772" text-anchor="middle" font-size="74" font-weight="700" fill="{PALETTE["ink"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{safe_label}</text>
  <text x="512" y="842" text-anchor="middle" font-size="26" letter-spacing="5" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">PLACEHOLDER ANIMATION</text>
  {category_markup}
</svg>"""


def mock_style_reference_svg(*, category_name: str = "Zemědělské stroje") -> str:
    swatches = [
        ("Cream", PALETTE["cream"], "#E8DCC8"),
        ("Soft red", PALETTE["red"], "#FFFFFF"),
        ("Muted green", PALETTE["green"], "#FFFFFF"),
        ("Mustard", PALETTE["yellow"], "#3B342C"),
        ("Dusty blue", PALETTE["blue"], "#FFFFFF"),
        ("Warm brown", PALETTE["brown"], "#FFFFFF"),
    ]
    swatch_markup = "\n".join(
        f"""<g>
      <rect x="{112 + index * 136}" y="796" width="112" height="88" rx="18" fill="{fill}" stroke="#00000018"/>
      <text x="{112 + index * 136 + 56}" y="914" text-anchor="middle" font-size="15" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{_xml(name)}</text>
    </g>"""
        for index, (name, fill, _text) in enumerate(swatches)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024" role="img" aria-label="Style reference">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFDF8"/>
      <stop offset="1" stop-color="{PALETTE["cream"]}"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="16" stdDeviation="20" flood-color="#000000" flood-opacity="0.12"/>
    </filter>
  </defs>
  <rect width="1024" height="1024" fill="url(#bg)"/>
  <text x="512" y="106" text-anchor="middle" font-size="44" font-weight="700" fill="{PALETTE["ink"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">STYLE REFERENCE</text>
  <text x="512" y="150" text-anchor="middle" font-size="24" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">{_xml(category_name)} · placeholder</text>
  <rect x="272" y="196" width="480" height="480" rx="72" fill="{PALETTE["red"]}" opacity="0.14" filter="url(#shadow)"/>
  <text x="512" y="520" text-anchor="middle" font-size="300" font-family="system-ui, 'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif">🚜</text>
  <text x="512" y="742" text-anchor="middle" font-size="28" letter-spacing="4" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">SOFT 3D · WARM PASTEL · CREAM BACKGROUND</text>
  {swatch_markup}
  <text x="512" y="972" text-anchor="middle" font-size="20" fill="{PALETTE["muted"]}" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif">Replace with the generated style image before producing real assets.</text>
</svg>"""


def _xml(value: object) -> str:
    return html.escape(str(value), quote=True)
