import pytest

from src.config.settings import settings


@pytest.fixture
def context(context):
    context.set_default_timeout(settings.timeout)
    yield context
