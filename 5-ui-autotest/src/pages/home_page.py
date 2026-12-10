from src.core.base_page import BasePage
from src.pages.animated_button_page import AnimatedButtonPage
from src.pages.disabled_input_page import DisabledInputPage
from src.pages.file_upload_page import FileUploadPage


class HomePage(BasePage):
    path = "/home"

    def wait_ready(self):
        self.page.get_by_role("link", name="File Upload").wait_for(state="visible")

    def go_to_file_upload(self):
        self.page.get_by_role("link", name="File Upload").click()
        return FileUploadPage(self.page)

    def go_to_animated_button(self):
        self.page.get_by_role("link", name="Animated Button").click()
        return AnimatedButtonPage(self.page)

    def go_to_disabled_input(self):
        self.page.get_by_role("link", name="Disabled Input").click()
        return DisabledInputPage(self.page)
