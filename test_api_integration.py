
import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.config import config


client = TestClient(app)


def test_home():

    response = client.get("/")

    assert response.status_code == 200


def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_chat_without_api_key(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)
    monkeypatch.setattr(config, "BACKEND_API_KEY", "test-key")

    response = client.post(
        "/chat",
        json={
            "message": "Hello",
            "thread_id": "test_user"
        }
    )

    assert response.status_code == 401


def test_chat_invalid_api_key(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)
    monkeypatch.setattr(config, "BACKEND_API_KEY", "test-key")

    response = client.post(
        "/chat",
        headers={"X-API-Key": "wrong-key"},
        json={
            "message": "Hello",
            "thread_id": "test_user"
        }
    )

    assert response.status_code == 401


def test_public_chat_blocked(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "BACKEND_API_KEY", "test-key")

    response = client.post(
        "/chat",
        headers={"X-API-Key": "test-key"},
        json={
            "message": "Hello",
            "thread_id": "test_user"
        }
    )

    assert response.status_code == 403


def test_public_upload_blocked(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "BACKEND_API_KEY", "test-key")

    response = client.post(
        "/upload",
        headers={"X-API-Key": "test-key"},
        files={
            "file": (
                "test.txt",
                b"Temporary test content",
                "text/plain"
            )
        },
        data={"thread_id": "test_user"}
    )

    assert response.status_code == 403


def test_upload_without_api_key(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)
    monkeypatch.setattr(config, "BACKEND_API_KEY", "test-key")

    response = client.post(
        "/upload",
        files={
            "file": (
                "test.txt",
                b"Temporary test content",
                "text/plain"
            )
        }
    )

    assert response.status_code == 401
