from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from backend.config import config
from backend.integrations import telegram_bot as bot


@pytest.fixture
def mock_update():

    user = SimpleNamespace(
        id=123456789,
        is_bot=False,
        first_name="Test User"
    )

    chat = SimpleNamespace(
        id=123456789,
        type="private"
    )

    message = SimpleNamespace(
        text="",
        reply_text=AsyncMock()
    )

    return SimpleNamespace(
        effective_user=user,
        effective_chat=chat,
        message=message,
        effective_message=message
    )


@pytest.fixture
def mock_context():

    return SimpleNamespace(args=[])


@pytest.fixture
def routing_handlers(monkeypatch):

    names = [
        "handle_gmail",
        "handle_calendar",
        "handle_cloud_general_message",
        "handle_message",
        "handle_youtube"
    ]

    handlers = {}

    for name in names:

        handler = AsyncMock()

        monkeypatch.setattr(bot, name, handler)

        handlers[name] = handler

    return handlers


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "message",
    [
        "Show my unread emails",
        "Show my schedule today",
        "Show my emails and calendar"
    ]
)
async def test_google_disabled(
    monkeypatch,
    mock_update,
    mock_context,
    routing_handlers,
    message
):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", False
    )

    mock_update.message.text = message

    await bot.handle_natural_message(
        mock_update, mock_context
    )

    mock_update.message.reply_text.assert_awaited_once()

    response = (
        mock_update.message.reply_text.call_args.args[0]
    )

    assert "unavailable in public mode" in response

    for handler in routing_handlers.values():
        handler.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "message, expected_handler",
    [
        ("Show my unread emails", "handle_gmail"),
        ("Show my schedule today", "handle_calendar"),
        (
            "What is machine learning?",
            "handle_cloud_general_message"
        )
    ]
)
async def test_google_enabled(
    monkeypatch,
    mock_update,
    mock_context,
    routing_handlers,
    message,
    expected_handler
):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", True
    )

    mock_update.message.text = message

    await bot.handle_natural_message(
        mock_update, mock_context
    )

    for name, handler in routing_handlers.items():

        if name == expected_handler:
            handler.assert_awaited_once()
        else:
            handler.assert_not_awaited()


@pytest.mark.asyncio
async def test_public_general_chat(
    monkeypatch,
    mock_update,
    mock_context,
    routing_handlers
):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", False
    )

    mock_update.message.text = "What is Python?"

    await bot.handle_natural_message(
        mock_update, mock_context
    )

    routing_handlers[
        "handle_cloud_general_message"
    ].assert_awaited_once()

    routing_handlers[
        "handle_message"
    ].assert_not_awaited()

    routing_handlers[
        "handle_gmail"
    ].assert_not_awaited()

    routing_handlers[
        "handle_calendar"
    ].assert_not_awaited()

    routing_handlers[
        "handle_youtube"
    ].assert_not_awaited()


@pytest.mark.asyncio
async def test_private_google_access(
    monkeypatch,
    mock_update,
    mock_context,
    routing_handlers
):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", False
    )

    monkeypatch.setattr(
        config, "TELEGRAM_ALLOWED_USER_ID", "123456789"
    )

    mock_update.message.text = "Show my unread emails"

    await bot.handle_natural_message(
        mock_update, mock_context
    )

    routing_handlers[
        "handle_gmail"
    ].assert_awaited_once()


@pytest.mark.asyncio
async def test_public_youtube_routing(
    monkeypatch,
    mock_update,
    mock_context,
    routing_handlers
):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", False
    )

    mock_update.message.text = (
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )

    await bot.handle_natural_message(
        mock_update, mock_context
    )

    routing_handlers[
        "handle_youtube"
    ].assert_awaited_once()

    routing_handlers[
        "handle_cloud_general_message"
    ].assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "handler_name",
    [
        "connect_google",
        "confirm_google",
        "google_status",
        "handle_gmail",
        "handle_calendar"
    ]
)
async def test_direct_google_handler_blocked(
    monkeypatch,
    mock_update,
    mock_context,
    handler_name
):

    monkeypatch.setattr(config, "PUBLIC_MODE", True)

    monkeypatch.setattr(
        config, "PUBLIC_GOOGLE_ENABLED", False
    )

    register_user = AsyncMock(
        side_effect=AssertionError(
            "Unexpected user registration"
        )
    )

    thread_call = AsyncMock(
        side_effect=AssertionError(
            "Unexpected database or Google operation"
        )
    )

    monkeypatch.setattr(
        bot, "register_telegram_user", register_user
    )

    monkeypatch.setattr(
        bot.asyncio, "to_thread", thread_call
    )

    handler = getattr(bot, handler_name)

    await handler(mock_update, mock_context)

    mock_update.message.reply_text.assert_awaited_once()

    response = (
        mock_update.message.reply_text.call_args.args[0]
    )

    assert "unavailable in public mode" in response

    register_user.assert_not_awaited()
    thread_call.assert_not_awaited()