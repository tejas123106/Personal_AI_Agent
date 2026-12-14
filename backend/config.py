
import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    # Application
    APP_NAME = os.getenv("APP_NAME", "Personal AI Agent")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

    # Ollama
    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL",
        "qwen2.5:3b"
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "nomic-embed-text"
    )

    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./data/assistant.db"
    )

    CHROMA_DB_PATH = os.getenv(
        "CHROMA_DB_PATH",
        "./data/croma_db"
    )

    # Internet Search
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

    # WhatsApp
    WHATSAPP_ACCESS_TOKEN = os.getenv(
        "WHATSAPP_ACCESS_TOKEN"
    )

    WHATSAPP_PHONE_NUMBER_ID = os.getenv(
        "WHATSAPP_PHONE_NUMBER_ID"
    )

    WHATSAPP_VERIFY_TOKEN = os.getenv(
        "WHATSAPP_VERIFY_TOKEN"
    )

    # Telegram Configuration

    TELEGRAM_BOT_TOKEN = os.getenv(
        "TELEGRAM_BOT_TOKEN", ""
    )

    TELEGRAM_ALLOWED_USER_ID = os.getenv(
        "TELEGRAM_ALLOWED_USER_ID", ""
    )

    BACKEND_API_URL = os.getenv(
        "BACKEND_API_URL",
        "http://127.0.0.1:8000"
    )

    BACKEND_API_KEY = os.getenv(
        "BACKEND_API_KEY", ""
    )

    # Gmail Configuration

    GMAIL_CREDENTIALS_PATH = os.getenv(
        "GMAIL_CREDENTIALS_PATH",
        "./credentials/credentials.json"
    )

    GMAIL_TOKEN_PATH = os.getenv(
        "GMAIL_TOKEN_PATH",
        "./credentials/token.json"
    )

    # Google Calendar Configuration

    CALENDAR_CREDENTIALS_PATH = os.getenv(
        "CALENDAR_CREDENTIALS_PATH",
        "./credentials/credentials.json"
    )

    CALENDAR_TOKEN_PATH = os.getenv(
        "CALENDAR_TOKEN_PATH",
        "./credentials/calendar_token.json"
    )

    CALENDAR_TIMEZONE = os.getenv(
        "CALENDAR_TIMEZONE",
        "Asia/Kolkata"
    )

    CALENDAR_ID = os.getenv(
        "CALENDAR_ID",
        "primary"
    )


    # Voice Assistant Configuration

    VOICE_ENABLED = os.getenv(
        "VOICE_ENABLED",
        "true"
    ).lower() == "true"

    WHISPER_MODEL = os.getenv(
        "WHISPER_MODEL",
        "base"
    )

    WHISPER_DEVICE = os.getenv(
        "WHISPER_DEVICE",
        "cpu"
    )

    WHISPER_COMPUTE_TYPE = os.getenv(
        "WHISPER_COMPUTE_TYPE",
        "int8"
    )

    AUDIO_STORAGE_PATH = os.getenv(
        "AUDIO_STORAGE_PATH",
        "./data/audio"
    )

    TTS_ENABLED = os.getenv(
        "TTS_ENABLED",
        "true"
    ).lower() == "true"

    TTS_VOICE = os.getenv(
        "TTS_VOICE",
        "en-IN-PrabhatNeural"
    )

    TTS_RATE = os.getenv(
        "TTS_RATE",
        "+0%"
    )

    TTS_VOLUME = os.getenv(
        "TTS_VOLUME",
        "+0%"
    )

    MAX_AUDIO_SIZE_MB = int(
        os.getenv(
            "MAX_AUDIO_SIZE_MB",
            "10"
        )
    )


config = Config()
