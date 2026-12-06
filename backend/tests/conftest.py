from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.v1.endpoints.resumes import get_resume_service
from app.main import app
from app.services.resume_service import ResumeService


@pytest.fixture
def upload_dir(tmp_path: Path) -> Path:
    """Provide an isolated temporary directory for resume uploads during tests."""
    return tmp_path / "uploads"


@pytest.fixture
def client(upload_dir: Path) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient with an isolated ResumeService upload directory."""
    app.dependency_overrides[get_resume_service] = lambda: ResumeService(
        upload_dir=str(upload_dir)
    )
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
