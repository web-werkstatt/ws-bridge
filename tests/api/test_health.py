"""Smoke-Test: GET /health → 200 OK."""

from fastapi.testclient import TestClient

from ws_bridge.main import create_app


def test_health() -> None:
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
