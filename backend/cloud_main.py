
import logging

from backend.routes.google_auth import router as google_auth_router

from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.config import config

from backend.integrations.telegram_bot import (
    build_application
)


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    telegram_app = build_application()

    app.state.telegram_app = telegram_app

    async with telegram_app:

        try:

            await telegram_app.start()

            await telegram_app.updater.start_polling(
                allowed_updates=["message"],
                drop_pending_updates=False
            )

            logger.info("Telegram bot started successfully")

            print("Cloud Telegram Bot is running...")

            yield

        finally:

            if telegram_app.updater.running:

                await telegram_app.updater.stop()

            if telegram_app.running:

                await telegram_app.stop()

            print("Cloud Telegram Bot stopped.")


app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description="Personal AI Agent Cloud Backend",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)
app.include_router(google_auth_router)


@app.get("/")
def home():

    return {
        "message": "Personal AI Agent Cloud Backend",
        "status": "success"
    }


@app.get("/health")
def health_check():

    telegram_app = app.state.telegram_app

    return {
        "status": "running",
        "deployment": "cloud",
        "telegram_running": (
            telegram_app.running
            and telegram_app.updater.running
        ),
        "llm_provider": config.LLM_PROVIDER,
        "memory_provider": config.MEMORY_PROVIDER,
        "rag_provider": config.RAG_PROVIDER,
        "public_mode": config.PUBLIC_MODE
    }
