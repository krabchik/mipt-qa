from src.core.base_page import BasePage


class DisabledInputPage(BasePage):
    path = "/disabledinput"

    def wait_ready(self):
        self.page.locator("#enableButton").wait_for(state="visible")

    def click_enable_button(self):
        self.page.locator("#enableButton").click()

    def wait_until_disabled(self):
        self.wait_until("() => document.querySelector('#inputField').hasAttribute('disabled')")

    def wait_until_enabled(self):
        self.wait_until("() => !document.querySelector('#inputField').hasAttribute('disabled')")

    def fill_input(self, text):
        field = self.page.locator("#inputField")
        field.fill(text)
        field.blur()

    def get_input_value(self):
        return self.page.locator("#inputField").input_value()

    def get_status(self):
        return self.page.locator("#opstatus").text_content()
