"""Phase 1 smoke tests for health, readiness, and system metadata."""

from fastapi.testclient import TestClient


def test_root_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "version" in payload
    assert "timestamp" in payload


def test_api_v1_health(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_probe(client: TestClient) -> None:
    response = client.get("/health/ready")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] in {"ready", "degraded"}
    assert "database" in payload["checks"]
    assert "redis" in payload["checks"]
    assert "storage" in payload["checks"]
    assert payload["checks"]["database"]["status"] == "ok"
    assert payload["checks"]["storage"]["status"] == "ok"


def test_system_info_honest_reporting(client: TestClient) -> None:
    response = client.get("/api/v1/system/info")
    assert response.status_code == 200
    payload = response.json()
    assert payload["active_image_model"] in {"vit_deepfake_dima806", "efficientnet_b0"}
    assert isinstance(payload["compute"]["pytorch_installed"], bool)
    assert isinstance(payload["trained_weights_found"], list)
    assert payload["implemented_phase"]


def test_openapi_docs_available(client: TestClient) -> None:
    response = client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "/api/v1/health" in schema["paths"]
    assert "/api/v1/system/info" in schema["paths"]
