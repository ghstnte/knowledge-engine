"""GET /health reports that the HTTP app is running."""

from fastapi.testclient import TestClient

from knowledge_engine.app import app


def test_health_returns_ok():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
