import pytest

from src.pages.home_page import HomePage


@pytest.mark.animated_button
def test_click_target_after_animation(page):
    button = HomePage(page).open().go_to_animated_button()

    button.start_animation()
    button.wait_for_animation_done()

    button.click_target()

    status = button.get_status()
    assert "spin" not in status
    assert "Moving Target clicked" in status


@pytest.mark.animated_button
def test_click_target_during_animation_shows_spin(page):
    button = HomePage(page).open().go_to_animated_button()

    button.start_animation()
    page.wait_for_timeout(1000) # чтоб кнопка немного подвигалась

    button.click_target_ignoring_animation()

    status = button.get_status()
    assert "spin" in status
    assert "Moving Target clicked" in status
