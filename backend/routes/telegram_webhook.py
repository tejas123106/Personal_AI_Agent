
import asyncio
import json
import logging
import secrets

from fastapi import APIRouter, Request, HTTPException
from telegram import Update

from backend.config import config

from backend.services.telegram_update_service import (
    save_telegram_update
)


router = APIRouter(tags=["Telegram"])

logger = logging.getLogger(__name__)

MAX_WEBHOOK_BODY_SIZE = 1024 * 1024


@router.post("/telegram/webhook")
async def telegram_webhook(request: Request):

    # Check deployment mode
    if config.TELEGRAM_MODE != "webhook":
        raise HTTPException(
            status_code=404,
            detail="Webhook is disabled"
        )

    # Verify webhook secret
    expected_secret = config.TELEGRAM_WEBHOOK_SECRET

    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token", ""
    )

    if not expected_secret:
        raise HTTPException(
            status_code=503,
            detail="Webhook is not configured"
        )

    if not secrets.compare_digest(
        received_secret.encode("utf-8"),
        expected_secret.encode("utf-8")
    ):
        raise HTTPException(
            status_code=403,
            detail="Unauthorized webhook request"
        )

    # Check Telegram application
    telegram_app = getattr(
        request.app.state,
        "telegram_app",
        None
    )

    if telegram_app is None or not telegram_app.running:
        raise HTTPException(
            status_code=503,
            detail="Telegram application unavailable"
        )

    # Limit incoming request size
    body = bytearray()

    async for chunk in request.stream():

        if len(body) + len(chunk) > MAX_WEBHOOK_BODY_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Webhook payload too large"
            )

        body.extend(chunk)

    # Validate Telegram update
    try:

        data = json.loads(body)

        if not isinstance(data, dict):
            raise ValueError("Invalid update")

        update_id = data.get("update_id")

        if type(update_id) is not int:
            raise ValueError("Invalid update ID")

        if not 0 <= update_id <= 9223372036854775807:
            raise ValueError("Invalid update ID")

        update = Update.de_json(
            data,
            telegram_app.bot
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid Telegram update"
        )

    # Ignore unsupported messages
    user = update.effective_user
    chat = update.effective_chat

    if (
        update.message is None
        or user is None
        or chat is None
        or chat.type != "private"
        or user.is_bot
    ):
        return {"ok": True}

    # Private mode authorization
    if not config.PUBLIC_MODE:

        if str(user.id) != str(
            config.TELEGRAM_ALLOWED_USER_ID
        ):
            return {"ok": True}

    # Store update in Supabase
    try:

        await asyncio.to_thread(
            save_telegram_update,
            data
        )

    except Exception as exc:

        logger.warning(
            "Telegram update storage failed: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to store Telegram update"
        )

    return {"ok": True}
