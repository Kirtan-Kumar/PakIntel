from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json()["version"] == "v1"


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["application"] == "PakIntel"
    assert response.json()["version"] == "v1"


def test_not_found_response():
    response = client.get("/not-found")

    assert response.status_code == 404
    assert response.json()["success"] is False