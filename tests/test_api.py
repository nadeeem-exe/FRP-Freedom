from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_recovery_checklist_requires_no_credentials():
    client = TestClient(app)
    response = client.get("/api/v1/recovery/checklist")
    assert response.status_code == 200
    assert response.json()
