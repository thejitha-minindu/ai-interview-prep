from pathlib import Path

import pytest
from fastapi import status
from fastapi.testclient import TestClient

UPLOAD_ENDPOINT = "/api/v1/resumes/upload"


def test_upload_valid_pdf_resume(client: TestClient, upload_dir: Path) -> None:
    """Uploading a valid PDF resume succeeds with HTTP 201 and saves the file."""
    pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF"
    files = {"file": ("candidate_resume.pdf", pdf_content, "application/pdf")}

    response = client.post(UPLOAD_ENDPOINT, files=files)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["filename"] == "candidate_resume.pdf"
    assert data["file_size_bytes"] == len(pdf_content)
    assert data["content_type"] == "application/pdf"
    assert data["status"] == "saved_temporarily"
    assert "uploaded_at" in data
    assert "message" in data

    saved_file = Path(data["saved_path"])
    assert saved_file.exists()
    assert saved_file.parent == upload_dir
    assert saved_file.read_bytes() == pdf_content


def test_upload_valid_docx_resume(client: TestClient, upload_dir: Path) -> None:
    """Uploading a valid DOCX resume succeeds with HTTP 201 and saves the file."""
    docx_content = b"PK\x03\x04mock-docx-resume-content"
    docx_mime = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    files = {"file": ("candidate_resume.docx", docx_content, docx_mime)}

    response = client.post(UPLOAD_ENDPOINT, files=files)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["filename"] == "candidate_resume.docx"
    assert data["file_size_bytes"] == len(docx_content)
    assert data["content_type"] == docx_mime
    assert data["status"] == "saved_temporarily"

    saved_file = Path(data["saved_path"])
    assert saved_file.exists()
    assert saved_file.parent == upload_dir
    assert saved_file.read_bytes() == docx_content


def test_upload_valid_txt_resume(client: TestClient, upload_dir: Path) -> None:
    """Uploading a valid TXT resume succeeds with HTTP 201."""
    txt_content = b"Jane Doe\nSoftware Engineer\nPython, FastAPI, React"
    files = {"file": ("resume.txt", txt_content, "text/plain")}

    response = client.post(UPLOAD_ENDPOINT, files=files)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["filename"] == "resume.txt"
    assert data["file_size_bytes"] == len(txt_content)
    assert Path(data["saved_path"]).exists()


@pytest.mark.parametrize(
    ("filename", "content_type", "expected_ext"),
    [
        ("malware.exe", "application/octet-stream", ".exe"),
        ("script.sh", "application/x-sh", ".sh"),
        ("photo.png", "image/png", ".png"),
    ],
)
def test_upload_invalid_file_type_rejected(
    client: TestClient,
    upload_dir: Path,
    filename: str,
    content_type: str,
    expected_ext: str,
) -> None:
    """Uploading an unsupported file type returns HTTP 400 with an error detail."""
    files = {"file": (filename, b"invalid file bytes", content_type)}

    response = client.post(UPLOAD_ENDPOINT, files=files)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert "detail" in data
    assert "Unsupported file type" in data["detail"]
    assert expected_ext in data["detail"]
    assert list(upload_dir.glob("*")) == []


def test_upload_missing_file_returns_unprocessable_entity(
    client: TestClient,
) -> None:
    """Sending a request without a file returns HTTP 422."""
    response = client.post(UPLOAD_ENDPOINT)

    assert response.status_code == 422
    data = response.json()
    assert "detail" in data
