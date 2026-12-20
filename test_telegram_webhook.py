
from types import SimpleNamespace
from unittest.mock import Mock
from telegram import Bot, Update
import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.config import config
from backend.routes.telegram_webhook import router


TEST_SECRET = "test_webhook_secret_123"
TEST_USER_ID = 123456789

HEADERS = {
    "X-Telegram-Bot-Api-Secret-Token": TEST_SECRET
}


def create_update(
    update_id=123456,
    user_id=TEST_USER_ID,
    chat_type="private"
):

    return {
        "update_id": update_id,
        "message": {
            "message_id": 1,
            "date": 1700000000,
            "chat": {
                "id": user_id,
                "type": chat_type
            },
            "from": {
                "id": user_id,
                "is_bot": False,
                "first_name": "Test User"
            },
            "text": "/start"
        }
    }


@pytest.fixture
def client(monkeypatch):

    monkeypatch.setattr(
        config, "TELEGRAM_MODE", "webhook"
    )

    monkeypatch.setattr(
        config, "TELEGRAM_WEBHOOK_SECRET", TEST_SECRET
    )

    monkeypatch.setattr(
        config, "PUBLIC_MODE", False
    )

    monkeypatch.setattr(
        config, "TELEGRAM_ALLOWED_USER_ID",
        str(TEST_USER_ID)
    )

    app = FastAPI()
    app.include_router(router)

    app.state.telegram_app = SimpleNamespace(
    running=True,
    bot=Bot(token="123456:TEST_BOT_TOKEN")
)
    

    storage_mock = Mock(return_value=True)

    monkeypatch.setattr(
        "backend.routes.telegram_webhook.save_telegram_update",
        storage_mock
    )

    app.state.storage_mock = storage_mock

    with TestClient(app) as test_client:
        yield test_client


def test_webhook_disabled(client, monkeypatch):

    monkeypatch.setattr(
        config, "TELEGRAM_MODE", "polling"
    )

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers=HEADERS
    )

    assert response.status_code == 404


def test_missing_secret(client):

    response = client.post(
        "/telegram/webhook",
        json=create_update()
    )

    assert response.status_code == 403


def test_invalid_secret(client):

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers={
            "X-Telegram-Bot-Api-Secret-Token": "wrong"
        }
    )

    assert response.status_code == 403


def test_unconfigured_secret(client, monkeypatch):

    monkeypatch.setattr(
        config, "TELEGRAM_WEBHOOK_SECRET", ""
    )

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers=HEADERS
    )

    assert response.status_code == 503


def test_invalid_update(client):

    response = client.post(
        "/telegram/webhook",
        json={"invalid": "data"},
        headers=HEADERS
    )

    assert response.status_code == 400


def test_invalid_json(client):

    response = client.post(
        "/telegram/webhook",
        content="invalid-json",
        headers=HEADERS
    )

    assert response.status_code == 400


def test_application_unavailable(client):

    client.app.state.telegram_app.running = False

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers=HEADERS
    )

    assert response.status_code == 503


def test_valid_update(client):

    payload = create_update()

    response = client.post(
        "/telegram/webhook",
        json=payload,
        headers=HEADERS
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}

    client.app.state.storage_mock.assert_called_once_with(
        payload
    )


def test_duplicate_update(client):

    client.app.state.storage_mock.return_value = False

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers=HEADERS
    )

    assert response.status_code == 200


def test_database_failure(client):

    client.app.state.storage_mock.side_effect = (
        RuntimeError("Database unavailable")
    )

    response = client.post(
        "/telegram/webhook",
        json=create_update(),
        headers=HEADERS
    )

    assert response.status_code == 503


def test_unauthorized_user(client):

    response = client.post(
        "/telegram/webhook",
        json=create_update(user_id=999999),
        headers=HEADERS
    )

    assert response.status_code == 200

    client.app.state.storage_mock.assert_not_called()


def test_group_message(client):

    response = client.post(
        "/telegram/webhook",
        json=create_update(chat_type="group"),
        headers=HEADERS
    )

    assert response.status_code == 200

    client.app.state.storage_mock.assert_not_called()


def test_oversized_payload(client):

    response = client.post(
        "/telegram/webhook",
        content=b"x" * (1024 * 1024 + 1),
        headers=HEADERS
    )

    assert response.status_code == 413

    client.app.state.storage_mock.assert_not_called()


def test_public_user(client, monkeypatch):

    monkeypatch.setattr(
        config, "PUBLIC_MODE", True
    )

    payload = create_update(user_id=999999)

    response = client.post(
        "/telegram/webhook",
        json=payload,
        headers=HEADERS
    )

    assert response.status_code == 200

    client.app.state.storage_mock.assert_called_once_with(
        payload
    )
