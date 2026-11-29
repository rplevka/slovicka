import pytest
from click.testing import CliRunner

from assetgen.config import get_settings


@pytest.fixture
def settings():
    return get_settings()


@pytest.fixture
def manifest_path(settings):
    return settings.default_manifest


@pytest.fixture
def runner():
    return CliRunner()
