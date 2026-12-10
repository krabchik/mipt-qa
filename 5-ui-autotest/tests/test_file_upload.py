import pytest

from src.pages.home_page import HomePage

SAMPLE_FILE = "test_data/sample.txt"


@pytest.mark.file_upload
def test_upload_file_via_file_input(page):
    upload = HomePage(page).open().go_to_file_upload()

    upload.attach_file(SAMPLE_FILE)

    assert upload.get_uploaded_files() == ["sample.txt"]
    assert "1 file(s) selected" in upload.get_status()


@pytest.mark.file_upload
def test_upload_file_via_drag_and_drop(page):
    upload = HomePage(page).open().go_to_file_upload()

    upload.drop_file("sample.txt")

    assert upload.get_uploaded_files() == ["sample.txt"]
    assert "1 file(s) selected" in upload.get_status()
