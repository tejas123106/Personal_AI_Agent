from unittest.mock import Mock

import pytest

from backend.config import config

from backend.routes import google_auth
from backend.services import google_oauth_service
from backend.services import pending_google_service


@pytest.fixture
def google_disabled(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config,
        "PUBLIC_GOOGLE_ENABLED",
        False
    )


def test_callback_blocked(google_disabled, monkeypatch):

    consume = Mock(
        side_effect=AssertionError(
            "Database must not be accessed"
        )
    )

    exchange = Mock(
        side_effect=AssertionError(
            "Google API must not be accessed"
        )
    )

    monkeypatch.setattr(
        google_auth,
        "consume_oauth_session",
        consume
    )

    monkeypatch.setattr(
        google_auth,
        "complete_google_authorization",
        exchange
    )

    response = google_auth.google_callback(
        code="test-code",
        state="test-state"
    )

    assert response.status_code == 403

    consume.assert_not_called()
    exchange.assert_not_called()


def test_login_url_blocked(google_disabled):

    with pytest.raises(PermissionError):

        google_oauth_service.generate_google_login_url(
            telegram_user_id=123456789
        )


def test_token_exchange_blocked(google_disabled):

    with pytest.raises(PermissionError):

        google_oauth_service.exchange_authorization_code(
            code="test-code",
            code_verifier="test-verifier"
        )


def test_pending_connection_blocked(google_disabled):

    with pytest.raises(PermissionError):

        pending_google_service.save_pending_google_connection(
            telegram_user_id=123456789,
            google_email="test@example.com",
            google_subject="test-subject",
            tokens={},
            expected_user_id=1,
            google_auth_generation=1
        )


def test_confirmation_blocked(google_disabled):

    with pytest.raises(PermissionError):

        pending_google_service.confirm_google_connection(
            telegram_user_id=123456789,
            confirmation_code="a" * 32
        )


@pytest.mark.parametrize(
    "public_mode,google_enabled",
    [
        (False, False),
        (False, True),
        (True, True)
    ]
)
def test_google_config_allowed(
    monkeypatch,
    public_mode,
    google_enabled
):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        public_mode
    )

    monkeypatch.setattr(
        config,
        "PUBLIC_GOOGLE_ENABLED",
        google_enabled
    )

    monkeypatch.setattr(
        config,
        "GOOGLE_CLIENT_ID",
        "test-client-id"
    )

    monkeypatch.setattr(
        config,
        "GOOGLE_CLIENT_SECRET",
        "test-client-secret"
    )

    monkeypatch.setattr(
        config,
        "GOOGLE_REDIRECT_URI",
        "http://localhost:8000/auth/google/callback"
    )

    google_oauth_service.validate_google_config()


def test_missing_oauth_state(monkeypatch):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        False
    )

    response = google_auth.google_callback(
        code="test-code",
        state=""
    )

    assert response.status_code == 400


def test_expired_oauth_session(monkeypatch):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        False
    )

    monkeypatch.setattr(
        google_auth,
        "consume_oauth_session",
        Mock(return_value=None)
    )

    response = google_auth.google_callback(
        code="test-code",
        state="expired-state"
    )

    assert response.status_code == 400


def test_callback_security_headers(monkeypatch):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        False
    )

    response = google_auth.google_callback()

    assert response.headers["cache-control"] == "no-store"

    assert response.headers["referrer-policy"] == "no-referrer"

    assert response.headers["x-content-type-options"] == "nosniff"

    assert "default-src 'none'" in (
        response.headers["content-security-policy"]
    )