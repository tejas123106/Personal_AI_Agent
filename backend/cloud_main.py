
import logging
import re

from contextlib import asynccontextmanager
from urllib.parse import urlparse

from fastapi import FastAPI, Request

from backend.config import config
from backend.integrations.telegram_bot import build_application
from backend.routes.google_auth import router as google_auth_router
from backend.routes.telegram_webhook import router as telegram_webhook_router

import asyncio

from backend.services.telegram_worker import (
    run_telegram_worker
)


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    mode = config.TELEGRAM_MODE

    if mode not in ("polling", "webhook"):
        raise RuntimeError("Invalid TELEGRAM_MODE")

    if mode == "webhook":

        parsed_url = urlparse(config.TELEGRAM_WEBHOOK_URL)

        if parsed_url.scheme != "https" or not parsed_url.hostname:
            raise RuntimeError(
                "A valid HTTPS webhook URL is required"
            )

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{1,256}",
            config.TELEGRAM_WEBHOOK_SECRET
        ):
            raise RuntimeError(
                "Invalid Telegram webhook secret"
            )

    telegram_app = build_application()

    app.state.telegram_app = telegram_app
    worker_task = None
    stop_event = asyncio.Event()

    async with telegram_app:

        try:

            await telegram_app.start()

            if mode == "polling":

                await telegram_app.bot.delete_webhook(
                    drop_pending_updates=False
                )

                await telegram_app.updater.start_polling(
                    allowed_updates=["message"],
                    drop_pending_updates=False
                )

                print("Telegram bot running in polling mode")
                

            else:

                registered = await telegram_app.bot.set_webhook(
                    url=config.TELEGRAM_WEBHOOK_URL,
                    secret_token=config.TELEGRAM_WEBHOOK_SECRET,
                    allowed_updates=["message"],
                    drop_pending_updates=False,
                    max_connections=1
                )

                if not registered:
                    raise RuntimeError(
                        "Telegram webhook registration failed"
                    )

                print("Telegram bot running in webhook mode")

                worker_task = asyncio.create_task(
                    run_telegram_worker(
                        telegram_app,
                        stop_event
                    )
                )

                app.state.telegram_worker = worker_task

                print("Telegram background worker started")

            yield

        
        finally:

            stop_event.set()

            if worker_task is not None:

                try:

                    await asyncio.wait_for(
                        worker_task,
                        timeout=15
                    )

                except asyncio.TimeoutError:

                    worker_task.cancel()

                    await asyncio.gather(
                        worker_task,
                        return_exceptions=True
                    )

                print("Telegram background worker stopped")

            if (
                telegram_app.updater is not None
                and telegram_app.updater.running
            ):
                await telegram_app.updater.stop()

            if telegram_app.running:
                await telegram_app.stop()

            print("Telegram bot stopped")



app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description="Personal AI Agent Cloud Backend",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)


# Register routes
app.include_router(google_auth_router)
app.include_router(telegram_webhook_router)


@app.get("/")
async def home():

    return {
        "message": "Personal AI Agent Cloud Backend",
        "status": "running"
    }


@app.get("/health")
async def health(request: Request):

    telegram_app = getattr(
        request.app.state,
        "telegram_app",
        None
    )

    telegram_running = bool(
        telegram_app and telegram_app.running
    )

    if config.TELEGRAM_MODE == "polling":

        telegram_running = bool(
            telegram_running
            and telegram_app.updater
            and telegram_app.updater.running
        )

    return {
        "status": "running",
        "deployment": "cloud",
        "telegram_running": telegram_running,
        "telegram_mode": config.TELEGRAM_MODE,
        "llm_provider": config.LLM_PROVIDER,
        "memory_provider": config.MEMORY_PROVIDER,
        "rag_provider": config.RAG_PROVIDER,
        "public_mode": config.PUBLIC_MODE
    }
