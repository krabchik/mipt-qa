from src.config.settings import settings


class BasePage:
    path = "/"

    def __init__(self, page):
        self.page = page

    def open(self):
        self.page.goto(settings.base_url + self.path)
        self.wait_ready()
        return self

    def wait_ready(self):
        pass

    def wait_until(self, expression, timeout=None):
        self.page.wait_for_function(expression, timeout=timeout or settings.timeout)
