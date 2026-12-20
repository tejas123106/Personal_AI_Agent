from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from telegram.ext import ApplicationHandlerStop

from backend.integrations import telegram_bot as bot


@pytest.fixture(autouse=True)
def setup_public_mode(monkeypatch):

    monkeypatch.setattr(
        bot.config, "PUBLIC_MODE", True
    )

    monkeypatch.setattr(
        bot.config, "PUBLIC_GOOGLE_ENABLED", False
    )

    monkeypatch.setattr(
        bot, "is_authorized", lambda update: True
    )


def make_update(text=None, document=None):

    message = SimpleNamespace(
        text=text,
        document=document,
        reply_text=AsyncMock()
    )

    return SimpleNamespace(
        effective_message=message,
        effective_user=SimpleNamespace(id=123456789)
    )


@pytest.mark.asyncio
async def test_normal_message_allowed(monkeypatch):

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(return_value={"accepted": True})
    )

    update = make_update("What is machine learning?")

    await bot.public_access_guard(update, None)

    update.effective_message.reply_text.assert_not_called()


@pytest.mark.asyncio
async def test_normal_message_without_consent(monkeypatch):

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(return_value={"accepted": False})
    )

    update = make_update("Hello")

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)

    update.effective_message.reply_text.assert_awaited_once()


@pytest.mark.asyncio
async def test_document_upload_allowed(monkeypatch):

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(return_value={"accepted": True})
    )

    update = make_update(
        document=SimpleNamespace(
            file_name="sample.pdf"
        )
    )

    await bot.public_access_guard(update, None)

    update.effective_message.reply_text.assert_not_called()


@pytest.mark.asyncio
async def test_document_without_consent(monkeypatch):

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(return_value={"accepted": False})
    )

    update = make_update(
        document=SimpleNamespace(
            file_name="sample.pdf"
        )
    )

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)


@pytest.mark.asyncio
async def test_unsupported_attachment():

    update = make_update()

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "command",
    [
        "/gmail",
        "/calendar",
        "/connect",
        "/confirm_google",
        "/google_status",
        "/multi",
        "/unknown"
    ]
)
async def test_restricted_commands(command):

    update = make_update(command)

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "command",
    [
        "/start",
        "/help",
        "/privacy",
        "/accept",
        "/privacy_status",
        "/revoke_ai",
        "/forget",
        "/forget_all",
        "/reset",
        "/delete_account",
        "/disconnect",
        "/delete_document"
    ]
)
async def test_unrestricted_commands(
    monkeypatch,
    command
):

    consent = Mock(
        side_effect=AssertionError(
            "Consent lookup should not occur"
        )
    )

    monkeypatch.setattr(
        bot, "get_user_consent", consent
    )

    update = make_update(command)

    await bot.public_access_guard(update, None)

    consent.assert_not_called()


@pytest.mark.asyncio
async def test_database_failure(monkeypatch):

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(side_effect=RuntimeError("Database unavailable"))
    )

    update = make_update("Hello")

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)


@pytest.mark.asyncio
async def test_unauthorized_user(monkeypatch):

    monkeypatch.setattr(
        bot,
        "is_authorized",
        lambda update: False
    )

    update = make_update("Hello")

    with pytest.raises(ApplicationHandlerStop):

        await bot.public_access_guard(update, None)


@pytest.mark.asyncio
async def test_private_mode(monkeypatch):

    monkeypatch.setattr(
        bot.config, "PUBLIC_MODE", False
    )

    update = make_update("/gmail")

    await bot.public_access_guard(update, None)


@pytest.mark.asyncio
async def test_google_enabled(monkeypatch):

    monkeypatch.setattr(
        bot.config,
        "PUBLIC_GOOGLE_ENABLED",
        True
    )

    monkeypatch.setattr(
        bot,
        "get_user_consent",
        Mock(return_value={"accepted": True})
    )

    update = make_update("/gmail")

    await bot.public_access_guard(update, None)