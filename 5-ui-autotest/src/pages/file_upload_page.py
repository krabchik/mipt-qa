from src.core.base_page import BasePage


class FileUploadPage(BasePage):
    path = "/upload"

    def __init__(self, page):
        super().__init__(page)
        self.frame = page.frame_locator("iframe")

    def wait_ready(self):
        self.frame.locator("#browse").wait_for(state="attached")

    def attach_file(self, path):
        self.frame.locator("#browse").set_input_files(path)

    def drop_file(self, filename, content="123"):
        self.frame.locator(".document-uploader").evaluate(
            """(element, [filename, content]) => {
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(new File([content], filename, {type: "text/plain"}));
                for (const type of ["dragenter", "dragover", "drop"]) {
                    element.dispatchEvent(new DragEvent(type, {
                        dataTransfer, bubbles: true, cancelable: true,
                    }));
                }
            }""",
            [filename, content],
        )

    def get_uploaded_files(self):
        self.frame.locator(".file-item").first.wait_for(state="visible")
        items = self.frame.locator(".file-item .file-info p")
        return [item.text_content() for item in items.all()]

    def get_status(self):
        return self.frame.locator(".success-file p").text_content()
