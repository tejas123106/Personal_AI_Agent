import pytest

from backend.config import config

from backend.services.public_access_service import (
    is_public_command_allowed
)


def test_allowed_public_commands(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", False)

    allowed_commands = [
        "/start",
        "/help",
        "/privacy",
        "/accept",
        "/privacy_status",
        "/revoke_ai",
        "/chat",
        "/remember",
        "/memories",
        "/forget",
        "/forget_all",
        "/usage",
        "/reset",
        "/search",
        "/youtube",
        "/rag",
        "/ragdoc",
        "/documents",
        "/document",
        "/delete_document",
        "/delete_account",
        "/disconnect"
    ]

    for command in allowed_commands:
        assert is_public_command_allowed(command), (
            f"Unexpected blocked command: {command}"
        )


def test_blocked_public_commands(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", False)

    blocked_commands = [
        "/gmail",
        "/calendar",
        "/connect",
        "/confirm_google",
        "/google_status",
        "/multi",
        "/unknown"
    ]

    for command in blocked_commands:
        assert not is_public_command_allowed(command), (
            f"Unexpected allowed command: {command}"
        )


def test_command_normalization(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", False)

    assert is_public_command_allowed("/chat@PersonalAIBot")
    assert is_public_command_allowed("/search@PersonalAIBot")
    assert is_public_command_allowed("/youtube@PersonalAIBot")
    assert is_public_command_allowed("/RAG@PersonalAIBot")

    assert not is_public_command_allowed("/gmail@PersonalAIBot")


def test_private_mode_access(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", False)

    assert is_public_command_allowed("/gmail")
    assert is_public_command_allowed("/calendar")
    assert is_public_command_allowed("/youtube")
    assert is_public_command_allowed("/rag")
    assert is_public_command_allowed("/connect")


def test_public_google_disabled(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", False)

    commands = [
        "/gmail",
        "/calendar",
        "/connect",
        "/confirm_google",
        "/google_status"
    ]

    for command in commands:
        assert not is_public_command_allowed(command)


def test_public_google_enabled(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)
    monkeypatch.setattr(config, "PUBLIC_GOOGLE_ENABLED", True)

    commands = [
        "/gmail",
        "/calendar",
        "/connect",
        "/confirm_google",
        "/google_status"
    ]

    for command in commands:
        assert is_public_command_allowed(command)

    assert not is_public_command_allowed("/unknown")
    assert not is_public_command_allowed("/multi")


def test_account_removal_always_available(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    for enabled in [True, False]:

        monkeypatch.setattr(
            config, "PUBLIC_GOOGLE_ENABLED", enabled
        )

        assert is_public_command_allowed("/disconnect")
        assert is_public_command_allowed("/delete_account")