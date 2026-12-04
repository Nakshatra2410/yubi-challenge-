
import pytest
from fastapi.testclient import TestClient

from voxguard.main import app, get_db


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


def test_create_unsafe_audit(client):
    response = client.post(
        "/calls/audit",
        json={
            "external_call_id": "API-TEST-001",
            "transcript": "Please share your OTP to verify your account.",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "UNSAFE"
    assert data["requires_human_review"] is True
    assert data["violation_count"] == 1
    assert data["violations"][0]["severity"] == "CRITICAL"


def test_duplicate_call_returns_conflict(client):
    payload = {
        "external_call_id": "API-TEST-002",
        "transcript": "Hello, how can I help you?",
    }

    first_response = client.post("/calls/audit", json=payload)
    second_response = client.post("/calls/audit", json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_get_existing_call(client):
    create_response = client.post(
        "/calls/audit",
        json={
            "external_call_id": "API-TEST-003",
            "transcript": "Hello customer.",
        },
    )

    assert create_response.status_code == 200

    response = client.get("/calls/API-TEST-003")

    assert response.status_code == 200
    assert response.json()["external_call_id"] == "API-TEST-003"


def test_get_existing_audit(client):
    create_response = client.post(
        "/calls/audit",
        json={
            "external_call_id": "API-TEST-004",
            "transcript": "Please share your OTP.",
        },
    )

    audit_id = create_response.json()["audit_id"]

    response = client.get(f"/audits/{audit_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "UNSAFE"
    assert response.json()["violation_count"] == 1


def test_missing_call_returns_404(client):
    response = client.get("/calls/UNKNOWN-CALL")

    assert response.status_code == 404


def test_missing_audit_returns_404(client):
    response = client.get("/audits/99999")

    assert response.status_code == 404


def test_empty_external_call_id_is_rejected(client):
    response = client.post(
        "/calls/audit",
        json={
            "external_call_id": "   ",
            "transcript": "Hello customer.",
        },
    )

    assert response.status_code == 422
