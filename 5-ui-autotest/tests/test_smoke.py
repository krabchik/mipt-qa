import re

import pytest
from playwright.sync_api import expect

from src.config.settings import settings


# Проверка соединения в обход паттернов
@pytest.mark.smoke
def test_home_page_opens(page):
    page.goto(settings.base_url)
    expect(page).to_have_title(re.compile("Playground"))
