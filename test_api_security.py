
import pytest

from fastapi import HTTPException

from backend.config import config

from backend.services.api_security_service import (
    verify_backend_api_key,
    restrict_legacy_api
)


def test_valid_api_key(monkeypatch):

    monkeypatch.setattr(
        config,
        "BACKEND_API_KEY",
        "temporary-test-key"
    )

    assert verify_backend_api_key(
        "temporary-test-key"
    ) is True


def test_invalid_api_key(monkeypatch):

    monkeypatch.setattr(
        config,
        "BACKEND_API_KEY",
        "temporary-test-key"
    )

    with pytest.raises(HTTPException) as exc:

        verify_backend_api_key("wrong-key")

    assert exc.value.status_code == 401


def test_missing_api_key(monkeypatch):

    monkeypatch.setattr(
        config,
        "BACKEND_API_KEY",
        "temporary-test-key"
    )

    with pytest.raises(HTTPException) as exc:

        verify_backend_api_key(None)

    assert exc.value.status_code == 401


def test_unconfigured_api_key(monkeypatch):

    monkeypatch.setattr(
        config,
        "BACKEND_API_KEY",
        ""
    )

    with pytest.raises(HTTPException) as exc:

        verify_backend_api_key("test-key")

    assert exc.value.status_code == 503


def test_public_mode_restriction(monkeypatch):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        True
    )

    with pytest.raises(HTTPException) as exc:

        restrict_legacy_api()

    assert exc.value.status_code == 403


def test_private_mode_access(monkeypatch):

    monkeypatch.setattr(
        config,
        "PUBLIC_MODE",
        False
    )

    assert restrict_legacy_api() is None
    