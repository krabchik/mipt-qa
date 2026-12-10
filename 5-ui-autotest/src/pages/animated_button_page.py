from src.core.base_page import BasePage


class AnimatedButtonPage(BasePage):
    path = "/animation"

    def wait_ready(self):
        self.page.locator("#animationButton").wait_for(state="visible")

    def start_animation(self):
        self.page.locator("#animationButton").click()
        self.wait_until("() => document.querySelector('#movingTarget').classList.contains('spin')")

    def wait_for_animation_done(self):
        self.wait_until("() => !document.querySelector('#movingTarget').classList.contains('spin')")

    def click_target(self):
        self.page.locator("#movingTarget").click()

    def click_target_ignoring_animation(self):
        self.page.locator("#movingTarget").dispatch_event("click")

    def get_status(self):
        return self.page.locator("#opstatus").text_content()