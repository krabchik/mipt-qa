import pytest

from src.pages.home_page import HomePage


@pytest.mark.disabled_input
def test_input_becomes_enabled_after_delay(page):
    form = HomePage(page).open().go_to_disabled_input()

    form.click_enable_button()
    form.wait_until_disabled()
    form.wait_until_enabled()

    form.fill_input("1")

    assert form.get_input_value() == "1"
    assert "Value changed to: 1" in form.get_status()

@pytest.mark.disabled_input
def test_input_becomes_enabled_without_delay(page):
    form = HomePage(page).open().go_to_disabled_input()

    form.fill_input("1")

    assert form.get_input_value() == "1"
    assert "Value changed to: 1" in form.get_status()
