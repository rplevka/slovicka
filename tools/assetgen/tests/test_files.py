from assetgen.files import format_bytes, sha256_text, slugify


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
