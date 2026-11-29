import math
import shutil
import struct
import subprocess
import wave

import pytest

from assetgen.files import audio_duration, format_bytes, sha256_text, slugify, trim_audio_silence


def test_slugify_czech():
    assert slugify("přívěs") == "prives"
    assert slugify("Zemědělské stroje") == "zemedelske-stroje"
    assert slugify("secí stroj") == "seci-stroj"
    assert slugify("  ") == "item"


def test_sha256_text_is_stable():
    assert sha256_text("ahoj") == sha256_text("ahoj")
    assert sha256_text("ahoj") != sha256_text("ahoj!")


def test_format_bytes():
    assert format_bytes(0) == "0 B"
    assert format_bytes(1024) == "1.0 KB"
    assert format_bytes(1024 * 1024) == "1.0 MB"


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg is not installed")
def test_trim_audio_silence_removes_padding(tmp_path):
    sample_rate = 24000
    samples = [0] * int(sample_rate * 0.5)
    samples += [
        int(0.3 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
        for index in range(int(sample_rate * 0.4))
    ]
    samples += [0] * int(sample_rate * 1.2)

    wav_path = tmp_path / "tone.wav"
    with wave.open(str(wav_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(struct.pack("<h", sample) for sample in samples))

    mp3_path = tmp_path / "tone.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(wav_path),
            "-c:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(mp3_path),
        ],
        check=True,
    )

    original = audio_duration(mp3_path)
    trimmed_path = tmp_path / "trimmed.mp3"
    trimmed_path.write_bytes(trim_audio_silence(mp3_path.read_bytes()))
    trimmed = audio_duration(trimmed_path)

    assert original is not None
    assert trimmed is not None
    assert trimmed < original - 0.8
    assert trimmed > 0.3
