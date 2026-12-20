
import asyncio
import logging
import time

from telegram import Update

from backend.config import config
from backend.services.telegram_update_service import (
    claim_next_update,
    complete_telegram_update,
    fail_telegram_update,
    cleanup_old_updates,
    recover_interrupted_updates,
    expire_pending_updates
)


logger = logging.getLogger(__name__)


async def process_pending_update(
    telegram_app,
    record: dict
):

    update_id = record["update_id"]
    attempt = record["attempts"]
    payload = record["payload"]

    try:

        if not isinstance(payload, dict):
            raise ValueError("Invalid update payload")

        update = Update.de_json(
            payload,
            telegram_app.bot
        )

    except Exception:

        await asyncio.to_thread(
            fail_telegram_update,
            update_id,
            attempt,
            False
        )

        return

    try:

        await asyncio.wait_for(
            telegram_app.process_update(update),
            timeout=config.TELEGRAM_PROCESSING_TIMEOUT_SECONDS
        )

    except asyncio.CancelledError:

        raise

    except Exception as exc:

        logger.warning(
            "Telegram processing interrupted: %s",
            type(exc).__name__
        )

        await asyncio.to_thread(
            fail_telegram_update,
            update_id,
            attempt,
            False
        )

        return

    completed = await asyncio.to_thread(
        complete_telegram_update,
        update_id,
        attempt
    )

    if not completed:

        logger.warning(
            "Telegram update completion was not recorded"
        )


async def run_telegram_worker(
    telegram_app,
    stop_event: asyncio.Event
):

    logger.info("Telegram background worker started")

    last_cleanup = 0.0

    while not stop_event.is_set():

        try:

            current_time = time.monotonic()

            if (
                current_time - last_cleanup >= 3600
                or last_cleanup == 0
            ):

                await asyncio.to_thread(
                    recover_interrupted_updates
                )

                await asyncio.to_thread(
                    expire_pending_updates
                )

                await asyncio.to_thread(
                    cleanup_old_updates
                )

                last_cleanup = current_time

            record = await asyncio.to_thread(
                claim_next_update
            )

            if record is None:

                await asyncio.sleep(2)

                continue

            await process_pending_update(
                telegram_app,
                record
            )

        except asyncio.CancelledError:

            raise

        except Exception as exc:

            logger.warning(
                "Telegram worker error: %s",
                type(exc).__name__
            )

            await asyncio.sleep(5)

    logger.info("Telegram background worker stopped")
