from fastapi import status
from fastapi.testclient import TestClient


def test_health_check_returns_ok(client: TestClient) -> None:
    """GET /api/v1/health returns HTTP 200 with status 'ok'."""
    response = client.get("/api/v1/health")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "ok"


def test_health_check_includes_service_metadata(client: TestClient) -> None:
    """GET /api/v1/health includes service name and environment metadata."""
    response = client.get("/api/v1/health")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "service" in data and isinstance(data["service"], str) and data["service"]
    assert (
        "environment" in data
        and isinstance(data["environment"], str)
        and data["environment"]
    )
