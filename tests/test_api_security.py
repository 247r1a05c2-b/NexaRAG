from fastapi.testclient import TestClient

import backend.main as main


def test_api_key_middleware_rejects_missing_key(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-api-key-with-at-least-32-characters")
    client = TestClient(main.app)
    response = client.get("/api/incidents")
    assert response.status_code == 401


def test_api_key_middleware_allows_valid_key(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-api-key-with-at-least-32-characters")
    client = TestClient(main.app)
    response = client.get("/api/incidents", headers={"X-API-Key": "test-api-key-with-at-least-32-characters"})
    assert response.status_code == 200
