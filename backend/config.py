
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

    LLM_PROVIDER = os.getenv(
        "LLM_PROVIDER", "ollama"
    )

    GROQ_API_KEY = os.getenv(
        "GROQ_API_KEY", ""
    )

    GROQ_MODEL = os.getenv(
        "GROQ_MODEL", "openai/gpt-oss-20b"
    )

    PUBLIC_MODE = (
        os.getenv("PUBLIC_MODE", "false").lower()
        == "true"
    )

    CLOUD_DATABASE_URL = os.getenv(
        "CLOUD_DATABASE_URL", ""
    )

    GOOGLE_CLIENT_ID = os.getenv(
        "GOOGLE_CLIENT_ID", ""
    )

    GOOGLE_CLIENT_SECRET = os.getenv(
        "GOOGLE_CLIENT_SECRET", ""
    )

    GOOGLE_REDIRECT_URI = os.getenv(
        "GOOGLE_REDIRECT_URI",
        "http://localhost:8000/auth/google/callback"
    )

    TOKEN_ENCRYPTION_KEY = os.getenv(
        "TOKEN_ENCRYPTION_KEY", ""
    )

    EMBEDDING_PROVIDER = os.getenv(
    "EMBEDDING_PROVIDER",
    "ollama"
    )

    CLOUD_EMBEDDING_MODEL = os.getenv(
        "CLOUD_EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    CLOUD_EMBEDDING_DIMENSION = int(
        os.getenv(
        "CLOUD_EMBEDDING_DIMENSION",
        "384"
        )
    )

    SUPABASE_URL = os.getenv(
    "SUPABASE_URL",
    ""
    )

    SUPABASE_SERVICE_KEY = os.getenv(
        "SUPABASE_SERVICE_KEY",
        ""
    )

    SUPABASE_STORAGE_BUCKET = os.getenv(
        "SUPABASE_STORAGE_BUCKET",
        "documents"
    )

    MAX_DOCUMENT_SIZE_MB = int(
        os.getenv(
            "MAX_DOCUMENT_SIZE_MB",
            "20"
        )
    )

    RAG_PROVIDER = os.getenv(
        "RAG_PROVIDER", "local"
    )

    RAG_TOP_K = int(
        os.getenv("RAG_TOP_K", "5")
    )

    RAG_MIN_SIMILARITY = float(
        os.getenv("RAG_MIN_SIMILARITY", "0.25")
    )

    RAG_MAX_CONTEXT_CHARS = int(
        os.getenv("RAG_MAX_CONTEXT_CHARS", "12000")
    )

    RAG_ALLOW_EXTERNAL_LLM = (
        os.getenv(
            "RAG_ALLOW_EXTERNAL_LLM", "false"
        ).lower() == "true"
    )

    MEMORY_PROVIDER = os.getenv(
        "MEMORY_PROVIDER", "local"
    )

    CLOUD_MEMORY_ENABLED = (
        os.getenv(
            "CLOUD_MEMORY_ENABLED", "false"
        ).lower() == "true"
    )

    MEMORY_HISTORY_LIMIT = int(
        os.getenv("MEMORY_HISTORY_LIMIT", "10")
    )

    MEMORY_TOP_K = int(
        os.getenv("MEMORY_TOP_K", "5")
    )

    MEMORY_MIN_SIMILARITY = float(
        os.getenv("MEMORY_MIN_SIMILARITY", "0.35")
    )

    MEMORY_MAX_ITEMS = int(
        os.getenv("MEMORY_MAX_ITEMS", "200")
    )

    MEMORY_ALLOW_EXTERNAL_LLM = (
        os.getenv(
            "MEMORY_ALLOW_EXTERNAL_LLM", "false"
        ).lower() == "true"
    )

    CLOUD_EMBEDDING_RUNTIME = os.getenv(
        "CLOUD_EMBEDDING_RUNTIME",
        "sentence_transformers"
    )

    FASTEMBED_CACHE_PATH = os.getenv(
        "FASTEMBED_CACHE_PATH",
        "./data/embedding_cache"
    )

    PRIVACY_POLICY_VERSION = os.getenv(
        "PRIVACY_POLICY_VERSION",
        "1.0"
    )


    RATE_LIMIT_ENABLED = (
        os.getenv(
            "RATE_LIMIT_ENABLED", "true"
        ).lower() == "true"
    )

    DAILY_CHAT_LIMIT = int(
        os.getenv("DAILY_CHAT_LIMIT", "30")
    )

    DAILY_SEARCH_LIMIT = int(
        os.getenv("DAILY_SEARCH_LIMIT", "10")
    )

    DAILY_YOUTUBE_LIMIT = int(
        os.getenv("DAILY_YOUTUBE_LIMIT", "5")
    )

    DAILY_RAG_LIMIT = int(
        os.getenv("DAILY_RAG_LIMIT", "15")
    )

    DAILY_SUMMARY_LIMIT = int(
        os.getenv("DAILY_SUMMARY_LIMIT", "2")
    )

    DAILY_UPLOAD_LIMIT = int(
        os.getenv("DAILY_UPLOAD_LIMIT", "3")
    )

    DAILY_GMAIL_LIMIT = int(
        os.getenv("DAILY_GMAIL_LIMIT", "20")
    )

    DAILY_CALENDAR_LIMIT = int(
        os.getenv("DAILY_CALENDAR_LIMIT", "20")
    )

    MAX_USER_DOCUMENTS = int(
        os.getenv("MAX_USER_DOCUMENTS", "10")
    )

    MAX_USER_STORAGE_MB = int(
        os.getenv("MAX_USER_STORAGE_MB", "50")
    )

    GLOBAL_DAILY_LLM_LIMIT = int(
        os.getenv("GLOBAL_DAILY_LLM_LIMIT", "200")
    )

    MAX_CONCURRENT_AI_REQUESTS = int(
        os.getenv("MAX_CONCURRENT_AI_REQUESTS", "2")
    )

    LLM_REQUEST_TIMEOUT = int(
        os.getenv("LLM_REQUEST_TIMEOUT", "60")
    )

    # Telegram Deployment Configuration
    TELEGRAM_MODE = os.getenv(
        "TELEGRAM_MODE", "polling"
    ).strip().lower()

    TELEGRAM_WEBHOOK_URL = os.getenv(
        "TELEGRAM_WEBHOOK_URL", ""
    ).strip()

    TELEGRAM_WEBHOOK_SECRET = os.getenv(
        "TELEGRAM_WEBHOOK_SECRET", ""
    ).strip()

    # Telegram Update Processing
    TELEGRAM_MAX_RETRIES = int(
        os.getenv("TELEGRAM_MAX_RETRIES", "3")
    )

    TELEGRAM_RETRY_DELAY_SECONDS = int(
        os.getenv("TELEGRAM_RETRY_DELAY_SECONDS", "30")
    )

    TELEGRAM_PROCESSING_TIMEOUT_SECONDS = int(
        os.getenv("TELEGRAM_PROCESSING_TIMEOUT_SECONDS", "600")
    )

    TELEGRAM_UPDATE_RETENTION_DAYS = int(
        os.getenv("TELEGRAM_UPDATE_RETENTION_DAYS", "7")
    )

    TELEGRAM_PENDING_RETENTION_HOURS = int(
        os.getenv("TELEGRAM_PENDING_RETENTION_HOURS", "24")
    )

    PUBLIC_GOOGLE_ENABLED = (
        os.getenv("PUBLIC_GOOGLE_ENABLED", "false").lower()
        == "true"
    )
config = Config()
