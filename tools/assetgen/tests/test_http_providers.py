import base64
import json

import httpx
import respx

from assetgen.mock import mock_wav
from assetgen.providers.animations import generate_animation
from assetgen.providers.images import generate_image
from assetgen.providers.tts import synthesize

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2S8sAAAAASUVORK5CYII=",
)
MP4 = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom"


def test_tts_http_binary(monkeypatch):
    monkeypatch.setenv("TTS_PROVIDER", "http")
    monkeypatch.setenv("TTS_URL", "https://tts.test/speech")
    monkeypatch.setenv("TTS_API_KEY", "secret")
    monkeypatch.setenv("TTS_RESPONSE_TYPE", "binary")
    audio = mock_wav("ahoj")

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post("https://tts.test/speech").mock(
            return_value=httpx.Response(
                200,
                content=audio,
                headers={"content-type": "audio/wav"},
            ),
        )
        result = synthesize(text="ahoj", voice="v", model="m", fmt="wav")

    assert route.called
    assert result.provider == "http"
    assert result.ext == "wav"
    assert result.data == audio


def test_azure_tts_ssml(monkeypatch):
    monkeypatch.setenv("TTS_PROVIDER", "azure")
    monkeypatch.setenv("TTS_URL", "https://speech.test/tts/cognitiveservices/v1")
    monkeypatch.setenv("TTS_API_KEY", "secret")
    monkeypatch.setenv("TTS_VOICE", "cs-CZ-VlastaNeural")
    monkeypatch.setenv("TTS_FORMAT", "mp3")
    monkeypatch.setenv("TTS_RATE", "+12%")
    monkeypatch.setenv("TTS_PITCH", "+2%")
    monkeypatch.setenv("TTS_SENTENCE_SILENCE_MS", "120")
    monkeypatch.setenv("TTS_LEADING_SILENCE_MS", "0")
    monkeypatch.setenv("TTS_TRAILING_SILENCE_MS", "0")
    monkeypatch.delenv("AZURE_OUTPUT_FORMAT", raising=False)
    audio = b"ID3\x04\x00\x00\x00\x00\x00\x00"

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post("https://speech.test/tts/cognitiveservices/v1").mock(
            return_value=httpx.Response(
                200,
                content=audio,
                headers={"content-type": "audio/mpeg"},
            ),
        )
        result = synthesize(
            text="Ahoj & <světe>",
            voice="cs-CZ-VlastaNeural",
            model=None,
            fmt="mp3",
        )

    assert route.called
    request = route.calls[0].request
    assert request.headers["Ocp-Apim-Subscription-Key"] == "secret"
    assert request.headers["X-Microsoft-OutputFormat"] == "audio-24khz-48kbitrate-mono-mp3"
    assert request.headers["Content-Type"] == "application/ssml+xml"
    body = request.content.decode("utf-8")
    assert 'xmlns:mstts="https://www.w3.org/2001/mstts"' in body
    assert '<voice name="cs-CZ-VlastaNeural" xml:lang="cs-CZ">' in body
    assert '<mstts:silence type="Leading" value="0ms"/>' in body
    assert '<mstts:silence type="Tailing" value="0ms"/>' in body
    assert '<mstts:silence type="Sentenceboundary" value="120ms"/>' in body
    assert '<prosody rate="+12%" pitch="+2%">Ahoj &amp; &lt;světe&gt;</prosody>' in body
    assert result.provider == "azure"
    assert result.ext == "mp3"
    assert result.data == audio


def test_elevenlabs_tts_request(monkeypatch):
    monkeypatch.setenv("TTS_PROVIDER", "elevenlabs")
    monkeypatch.setenv("ELEVENLABS_API_KEY", "secret")
    monkeypatch.setenv("ELEVENLABS_VOICE_ID", "voice123")
    monkeypatch.setenv("ELEVENLABS_MODEL", "eleven_v4")
    monkeypatch.setenv("ELEVENLABS_OUTPUT_FORMAT", "mp3_44100_128")
    monkeypatch.setenv("ELEVENLABS_LANGUAGE_CODE", "cs")
    monkeypatch.setenv("ELEVENLABS_STABILITY", "0.4")
    monkeypatch.setenv("ELEVENLABS_SIMILARITY_BOOST", "0.8")
    monkeypatch.setenv("ELEVENLABS_USE_SPEAKER_BOOST", "true")
    monkeypatch.delenv("ELEVENLABS_STYLE", raising=False)
    monkeypatch.delenv("ELEVENLABS_SPEED", raising=False)
    audio = b"ID3\x04\x00\x00\x00\x00\x00\x00"

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post(
            "https://api.elevenlabs.io/v1/text-to-speech/voice123?output_format=mp3_44100_128",
        ).mock(
            return_value=httpx.Response(
                200,
                content=audio,
                headers={"content-type": "audio/mpeg"},
            ),
        )
        result = synthesize(text="Ahoj & <světe>", voice=None, model=None, fmt="mp3")

    assert route.called
    request = route.calls[0].request
    assert request.headers["xi-api-key"] == "secret"
    assert request.headers["Accept"] == "audio/mpeg"
    body = json.loads(request.content)
    assert body["text"] == "Ahoj & <světe>"
    assert body["model_id"] == "eleven_v4"
    assert body["language_code"] == "cs"
    assert body["voice_settings"] == {
        "stability": 0.4,
        "similarity_boost": 0.8,
        "use_speaker_boost": True,
    }
    assert result.provider == "elevenlabs"
    assert result.ext == "mp3"
    assert result.data == audio
    assert result.voice == "voice123"


def test_image_http_base64(monkeypatch):
    monkeypatch.setenv("IMAGE_PROVIDER", "http")
    monkeypatch.setenv("IMAGE_URL", "https://image.test/generate")
    monkeypatch.setenv("IMAGE_RESPONSE_TYPE", "json")
    monkeypatch.setenv("IMAGE_RESPONSE_PATH", "data[0].b64_json")
    monkeypatch.setenv("IMAGE_RESPONSE_ENCODING", "base64")

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post("https://image.test/generate").mock(
            return_value=httpx.Response(
                200,
                json={"data": [{"b64_json": base64.b64encode(PNG).decode("ascii")}]},
            ),
        )
        result = generate_image(
            prompt="a red tractor",
            model="m",
            size="1024x1024",
            seed=0,
            reference_data_url=None,
            word=None,
            category=None,
        )

    assert route.called
    assert result.provider == "http"
    assert result.ext == "png"
    assert result.data == PNG


def test_animation_http_url(monkeypatch):
    monkeypatch.setenv("ANIMATION_PROVIDER", "http")
    monkeypatch.setenv("ANIMATION_URL", "https://anim.test/generate")
    monkeypatch.setenv("ANIMATION_RESPONSE_TYPE", "json")
    monkeypatch.setenv("ANIMATION_RESPONSE_PATH", "data[0].url")
    monkeypatch.setenv("ANIMATION_RESPONSE_ENCODING", "url")

    with respx.mock(assert_all_called=False) as mock:
        post_route = mock.post("https://anim.test/generate").mock(
            return_value=httpx.Response(
                200,
                json={"data": [{"url": "https://cdn.test/traktor.mp4"}]},
            ),
        )
        get_route = mock.get("https://cdn.test/traktor.mp4").mock(
            return_value=httpx.Response(
                200,
                content=MP4,
                headers={"content-type": "video/mp4"},
            ),
        )
        result = generate_animation(
            prompt="a red tractor idles",
            image_data_url="data:image/png;base64,abc",
            model="m",
            fmt="mp4",
            word=None,
            category=None,
        )

    assert post_route.called
    assert get_route.called
    assert result.provider == "http"
    assert result.ext == "mp4"
    assert result.data == MP4
