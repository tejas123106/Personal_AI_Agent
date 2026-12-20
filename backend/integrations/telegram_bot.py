
import logging
from pathlib import Path

from telegram import Update
from telegram.constants import ChatAction


from uuid import uuid4



from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from googleapiclient.errors import HttpError

import asyncio


from backend.services.account_access_service import (
    is_account_access_allowed
)

from backend.services.account_deletion_service import (
    delete_user_account
)

from backend.services.cloud_youtube_service import (
    process_cloud_youtube,
    extract_video_id
)

from backend.services.cloud_search_service import (
    process_cloud_search
)




from telegram.ext import ApplicationHandlerStop

from backend.services.public_access_service import (
    is_public_command_allowed
)

from backend.services.assistant_service import (
    ask_assistant,
    upload_document
)

from backend.services.rate_limit_service import (
    RateLimitExceeded,
    consume_usage,
    get_user_usage
)

from backend.services.document_quota_service import (
    get_document_usage
)

from backend.services.privacy_service import (
    get_user_consent,
    accept_privacy_policy,
    revoke_external_ai_consent
)

from backend.services.cloud_memory_service import (
    save_memory,
    list_memories,
    delete_memory,
    delete_all_memories
)

from backend.services.cloud_conversation_service import (
    reset_conversation
)

from backend.services.cloud_chat_service import (
    process_cloud_chat
)

from backend.services.document_management_service import (
    list_documents,
    get_document_details,
    remove_user_document
)

from backend.services.cloud_document_service import (
    process_cloud_document
)

from backend.services.cloud_rag_service import (
    answer_document_question
)

from backend.services.google_intent_service import (
    detect_google_intent,
    normalize_gmail_request,
    normalize_calendar_request
)

from backend.services.user_calendar_service import (
    process_calendar_request
)

from backend.services.user_gmail_service import (
    process_gmail_request
)

from backend.services.google_token_service import (
    GoogleReconnectRequired
)

from backend.services.google_disconnect_service import (
    disconnect_google_account
)

from backend.services.google_oauth_service import (
    generate_google_login_url
)

from backend.services.pending_google_service import (
    confirm_google_connection
)

from backend.services.google_account_service import (
    get_google_account
)

from backend.services.user_service import (
    register_user,
    get_user
)



from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from backend.config import config

from backend.services.assistant_service import (
    ask_assistant,
    upload_document
)


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 20 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".csv",
    ".xlsx"
}


# Check whether the user is authorized

def is_authorized(update):

    user = update.effective_user
    chat = update.effective_chat

    if user is None or chat is None:
        return False

    # Do not expose personal data in group chats.
    if chat.type != "private":
        return False

    if user.is_bot:
        return False

    if config.PUBLIC_MODE:
        return True

    allowed_user_id = str(
        config.TELEGRAM_ALLOWED_USER_ID
    ).strip()

    return str(user.id) == allowed_user_id



# Create a unique conversation ID
def get_thread_id(update: Update):

    return f"telegram_{update.effective_user.id}"


# Send long responses in multiple messages
async def send_long_message(update, text):

    max_length = 2000

    for index in range(0, len(text), max_length):

        await update.effective_message.reply_text(
            text[index:index + max_length]
        )


async def register_telegram_user(update: Update):

    telegram_user = update.effective_user

    if telegram_user is None:
        return None

    user = await asyncio.to_thread(
        register_user,
        telegram_user_id=telegram_user.id,
        username=telegram_user.username,
        first_name=telegram_user.first_name,
        last_name=telegram_user.last_name,
        language_code=telegram_user.language_code or "en"
    )

    return user


# Start command

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    try:

        user = await register_telegram_user(update)

        if user is None:
            return

        if not user["is_active"]:

            await update.message.reply_text(
                "Your account is currently inactive."
            )

            return

        first_name = user["first_name"] or "User"

        welcome_message = (
            f"Hello {first_name}!\n\n"
            "Welcome to Personal AI Agent.\n\n"
            "I can help you with:\n\n"
            "• General AI conversations\n"
            "• Document analysis\n"
            "• Real-time internet search\n"
            "• YouTube video summarization\n"
            "• Voice conversations\n"
            "• Personalized memory\n\n"
            "Individual Gmail and Google Calendar "
            "authentication is coming soon.\n\n"
            "Your account has been registered "
            "successfully.\n\n"
            "Type /help to view available commands."
        )

        await update.message.reply_text(
            welcome_message
        )

    except Exception as error:

        print(
            "Registration error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to register your account. "
            "Please try again later."
        )




async def profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    try:

        telegram_user = update.effective_user

        user = await asyncio.to_thread(
            get_user,
            telegram_user.id
        )

        if user is None:

            await update.message.reply_text(
                "Please use /start to register."
            )

            return

        username = user["username"] or "Not set"

        status = (
            "Active"
            if user["is_active"]
            else "Inactive"
        )

        message = (
            "Your Profile\n\n"
            f"Name: {user['first_name'] or 'User'}\n"
            f"Username: {username}\n"
            f"Telegram ID: {user['telegram_user_id']}\n"
            f"Account ID: {user['id']}\n"
            f"Account status: {status}\n\n"
            "Google authentication: Coming soon\n"
            "Gmail connection: Not available yet\n"
            "Calendar connection: Not available yet"
        )

        await update.message.reply_text(message)

    except Exception as error:

        print(
            "Profile error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve your profile."
        )

# Help command
async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    await update.effective_message.reply_text(
        "Available commands:\n\n"
        "/start - Start the assistant\n"
        "/help - Show available commands\n"
        "/search <question> - Internet search\n"
        "/rag <question> - Document questions\n"
        "/youtube <link or question> - Video assistant\n\n"
        "Supported documents:\n"
        "/gmail <question> - Gmail assistant\n"
        "/calendar <question> - Google Calendar assistant\n"
        "DOCUMENT ASSISTANT\n"
        "Upload a PDF, DOCX, TXT, CSV or XLSX file.\n"
        "/rag <question> - Ask about your documents\n\n"
        "PDF, DOCX, TXT, CSV and XLSX"
    )


# Handle text messages
async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    message = update.effective_message.text

    thread_id = get_thread_id(update)

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    try:

        result = await ask_assistant(
            message,
            thread_id
        )

        answer = result.get(
            "answer",
            "No response generated."
        )

        sources = result.get("sources", [])

        if sources:

            answer += "\n\nSources:\n"

            for index, source in enumerate(
                sources, start=1
            ):

                if source.get("url"):

                    title = source.get(
                        "title",
                        f"Source {index}"
                    )

                    answer += (
                        f"\n{index}. {title}\n"
                        f"{source['url']}\n"
                    )

                elif source.get("file"):

                    filename = source["file"]
                    page = source.get("page")
                    sheet = source.get("sheet")

                    answer += f"\n{index}. {filename}"

                    if page is not None:
                        answer += f" - Page {page}"

                    if sheet is not None:
                        answer += f" - Sheet {sheet}"

                    answer += "\n"

        await send_long_message(update, answer)

    except Exception as e:

        logger.error(
            "Assistant error: %s",
            type(e).__name__
        )

        await update.effective_message.reply_text(
            "Unable to process your request.\n"
            "Please check the FastAPI backend "
            "and Ollama."
        )


# Handle document uploads



async def handle_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message or not update.message.document:
        return

    telegram_user_id = update.effective_user.id

    document = update.message.document

    filename = document.file_name or ""

    allowed_extensions = {
        ".pdf",
        ".docx",
        ".txt",
        ".csv",
        ".xlsx"
    }

    extension = Path(filename).suffix.lower()

    if extension not in allowed_extensions:

        await update.message.reply_text(
            "Unsupported file type.\n\n"
            "Supported formats:\n"
            "PDF, DOCX, TXT, CSV and XLSX."
        )

        return

    max_size = (
        min(config.MAX_DOCUMENT_SIZE_MB, 20)
        * 1024 * 1024
    )

    if (
        document.file_size is not None
        and document.file_size > max_size
    ):

        await update.message.reply_text(
            "File exceeds the maximum allowed size."
        )

        return

    status_message = await update.message.reply_text(
        "Document received.\n\n"
        "Processing your document. Please wait..."
    )

    stage = "User registration"

    try:

        await register_telegram_user(update)

        stage = "Telegram file download"

        telegram_file = await document.get_file()

        content = bytes(
            await telegram_file.download_as_bytearray()
        )

        if len(content) > max_size:
            raise ValueError("File size limit exceeded")

        if config.RAG_PROVIDER == "cloud":

            stage = "Cloud document processing"

            result = await asyncio.to_thread(
                process_cloud_document,
                telegram_user_id,
                filename,
                content
            )

            total_chunks = result["total_chunks"]

        else:

            stage = "Local document processing"

            result = await upload_document(
                filename,
                content,
                get_thread_id(update)
            )

            total_chunks = result.get("chunks", 0)

        stage = "Telegram response"

        await status_message.edit_text(
            "Document uploaded successfully!\n\n"
            f"File: {filename}\n"
            f"Text chunks: {total_chunks}\n"
            "Status: Ready\n\n"
            "You can now ask questions using:\n"
            "/rag your question\n\n"
            "Example:\n"
            "/rag Explain the main concepts."
        )

    except RateLimitExceeded as exc:

        await status_message.edit_text(
            str(exc)
        )

    except PermissionError:

        await status_message.edit_text(
            "Your account is not authorized "
            "to upload documents."
        )

    except ValueError as exc:

        logging.getLogger(__name__).error(
            "Document validation failed at %s: %s",
            stage,
            type(exc).__name__
        )

        await status_message.edit_text(
            "The document could not be processed. "
            "Check its format, size and readable text."
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Document processing failed at %s: %s",
            stage,
            type(exc).__name__
        )

        await status_message.edit_text(
            "Document processing failed. "
            "Please try again later."
        )



async def handle_rag(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    telegram_user_id = update.effective_user.id

    question = " ".join(
        context.args or []
    ).strip()

    if not question:

        await update.message.reply_text(
            "Ask a question about your uploaded "
            "documents.\n\n"
            "Usage:\n"
            "/rag your question\n\n"
            "Examples:\n"
            "/rag Summarize the document\n"
            "/rag Explain machine learning\n"
            "/rag What are the key findings?"
        )

        return

    if len(question) > 4000:

        await update.message.reply_text(
            "Your question is too long."
        )

        return

    if config.RAG_PROVIDER != "cloud":

        await handle_message(update, context)

        return

    try:

        await register_telegram_user(update)

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            answer_document_question,
            telegram_user_id,
            question
        )

        answer = result["answer"]

        sources = result.get("sources", [])

        if sources:

            answer += "\n\nSources:\n"

            for source in sources:

                reference = (
                    f"[Source {source['id']}] "
                    f"{source['filename']}"
                )

                if source.get("page") is not None:

                    reference += (
                        f" - Page {source['page']}"
                    )

                if source.get("sheet") is not None:

                    reference += (
                        f" - Sheet {source['sheet']}"
                    )

                answer += reference + "\n"

        await send_long_message(
            update,
            answer
        )

    except PermissionError:

        await update.message.reply_text(
            "You are not authorized to access "
            "these documents."
        )

    except Exception as exc:

        logging.getLogger(__name__).exception(
            "Cloud RAG failed"
        )

        await update.message.reply_text(
            "Unable to answer your document question. "
            "Please try again later."
        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )


async def handle_voice(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    if config.PUBLIC_MODE or not config.VOICE_ENABLED:

        await update.message.reply_text(
            "Voice assistant is currently disabled."
        )

        return

    # Lazy imports for local voice functionality

    from backend.services.voice_service import (
        process_voice_message,
        create_voice_response,
        cleanup_audio
    )

    voice = update.message.voice

    if voice is None:
        return

    max_size = config.MAX_AUDIO_SIZE_MB * 1024 * 1024

    if voice.file_size and voice.file_size > max_size:

        await update.message.reply_text(
            f"Maximum audio size is "
            f"{config.MAX_AUDIO_SIZE_MB} MB."
        )

        return

    if voice.duration > 120:

        await update.message.reply_text(
            "Please send a voice message "
            "shorter than 2 minutes."
        )

        return

    input_path = None
    output_path = None

    try:

        await update.message.reply_text(
            "🎙️ Voice received. Processing your audio..."
        )

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

        audio_directory = Path(
            config.AUDIO_STORAGE_PATH
        )

        audio_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        input_path = audio_directory / (
            f"input_{uuid4().hex}.ogg"
        )

        telegram_file = await context.bot.get_file(
            voice.file_id
        )

        await telegram_file.download_to_drive(
            custom_path=input_path
        )

        if input_path.stat().st_size > max_size:
            raise ValueError("Audio file too large.")

        thread_id = get_thread_id(update)

        result = await process_voice_message(
            audio_path=str(input_path),
            thread_id=thread_id
        )

        transcription = result["transcription"]
        answer = result["answer"]
        language = result["language"]
        intent = result["intent"]

        message = (
            f"🎙️ Transcription:\n"
            f"{transcription}\n\n"
            f"🤖 AI Response:\n"
            f"{answer}"
        )

        sources = result.get("sources", [])

        if sources:

            message += "\n\nSources:\n"

            for source in sources:

                reference = (
                    source.get("url")
                    or source.get("file")
                    or source.get("title")
                    or ""
                )

                if reference:
                    message += f"- {reference}\n"

        for i in range(0, len(message), 3500):

            await update.message.reply_text(
                message[i:i + 3500]
            )

        try:

            output_path = await create_voice_response(
                text=answer,
                language=language,
                intent=intent
            )

            if output_path:

                await context.bot.send_chat_action(
                    chat_id=update.effective_chat.id,
                    action=ChatAction.UPLOAD_VOICE
                )

                with open(output_path, "rb") as audio:

                    await update.message.reply_voice(
                        voice=audio
                    )

        except Exception as error:

            print(
                "TTS error:",
                type(error).__name__
            )

            await update.message.reply_text(
                "Text response generated successfully, "
                "but audio generation failed."
            )

    except Exception as error:

        print(
            "Voice processing error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to process your voice message. "
            "Please try again."
        )

    finally:

        cleanup_audio(input_path)
        cleanup_audio(output_path)


async def connect_google(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    # Public Google access restriction
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        await update.message.reply_text(
            "Google account connection is currently "
            "unavailable in public mode."
        )

        return

    try:

        user = await register_telegram_user(update)

        if user is None or not user["is_active"]:
            return

        existing_account = await asyncio.to_thread(
            get_google_account,
            update.effective_user.id
        )

        if existing_account:

            await update.message.reply_text(
                "Your Google account is already connected.\n\n"
                f"Email: {existing_account['google_email']}\n\n"
                "Use /google_status to check your connection."
            )

            return

        result = await asyncio.to_thread(
            generate_google_login_url,
            update.effective_user.id
        )

        keyboard = [
            [
                InlineKeyboardButton(
                    "Connect Google Account",
                    url=result["authorization_url"]
                )
            ]
        ]

        await update.message.reply_text(
            "Connect your Google account\n\n"
            "This allows me to access your Gmail and "
            "Google Calendar with your permission.\n\n"
            "Access is read-only.\n"
            "This login link expires in 10 minutes.\n\n"
            "Do not share your login link.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except Exception as error:

        print(
            "Google connection error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to generate Google login link."
        )


async def confirm_google(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    # Public Google access restriction
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        await update.message.reply_text(
            "Google account connection is currently "
            "unavailable in public mode."
        )

        return

    if len(context.args) != 1:

        await update.message.reply_text(
            "Usage: /confirm_google <confirmation_code>\n\n"
            "Use the code displayed after Google login."
        )

        return

    confirmation_code = context.args[0].strip()

    try:

        result = await asyncio.to_thread(
            confirm_google_connection,
            update.effective_user.id,
            confirmation_code
        )

        await update.message.reply_text(
            "Google account connected successfully!\n\n"
            f"Email: {result['google_email']}\n\n"
            "Your authorization is securely stored.\n\n"
            "Use /google_status to check your connection."
        )

    except ValueError:

        await update.message.reply_text(
            "Invalid or expired confirmation.\n\n"
            "Please use /connect to try again."
        )

    except Exception as error:

        print(
            "Google confirmation error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to confirm your Google connection."
        )

async def google_status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    # Public Google access restriction
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        await update.message.reply_text(
            "Google account connection is currently "
            "unavailable in public mode."
        )

        return

    try:

        account = await asyncio.to_thread(
            get_google_account,
            update.effective_user.id
        )

        if account is None:

            await update.message.reply_text(
                "Google account is not connected.\n\n"
                "Use /connect to connect your account."
            )

            return

        await update.message.reply_text(
            "Google Account Status\n\n"
            "Connection: Saved\n"
            f"Email: {account['google_email']}\n"
            "Permissions: Gmail and Calendar read-only\n"
            "Token storage: Encrypted\n\n"
            "Live Google API access is not yet verified."
        )

    except Exception as error:

        print(
            "Google status error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve Google account status."
        )

async def disconnect_google(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if context.args != ["confirm"]:

        await update.message.reply_text(
            "Disconnect Google Account\n\n"
            "This will remove your saved Google credentials "
            "and request revocation of Google access.\n\n"
            "To confirm, send:\n"
            "/disconnect confirm"
        )

        return

    try:

        result = await asyncio.to_thread(
            disconnect_google_account,
            update.effective_user.id
        )

        if result["revoked"] is False:

            await update.message.reply_text(
                "Your saved Google credentials have been removed.\n\n"
                "However, Google revocation could not be verified.\n\n"
                "Remove this application's access manually at:\n"
                "https://myaccount.google.com/connections"
            )

            return

        if not result["had_credentials"]:

            await update.message.reply_text(
                "No saved Google account was found.\n"
                "Pending login sessions have been cancelled."
            )

            return

        await update.message.reply_text(
            "Google account disconnected successfully!\n\n"
            "Google authorization revoked.\n"
            "Stored credentials removed.\n"
            "Pending login sessions cancelled.\n\n"
            "Use /connect to connect again."
        )

    except Exception as error:

        print(
            "Google disconnect error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to disconnect your Google account."
        )



async def handle_search(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    request_text: str | None = None
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    telegram_user_id = update.effective_user.id

    question = (
        request_text or " ".join(context.args or [])
    ).strip()

    if not question:

        await update.message.reply_text(
            "Usage: /search <question>\n\n"
            "Example: /search Latest AI developments"
        )

        return

    if len(question) > 1000:

        await update.message.reply_text(
            "Search question is too long."
        )

        return

    try:

        await register_telegram_user(update)

        await update.message.chat.send_action(
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            process_cloud_search,
            telegram_user_id,
            question
        )

        await send_long_message(
            update,
            result
        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )

    except PermissionError:

        await update.message.reply_text(
            "Internet search requires external AI consent.\n\n"
            "Read /privacy and use /accept cloud "
            "to enable cloud processing."
        )

    except ValueError as exc:

        await update.message.reply_text(
            str(exc)
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Cloud search failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Internet search is temporarily unavailable. "
            "Please try again later."
        )


async def handle_gmail(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    request_text: str | None = None
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        await update.message.reply_text(
            "Gmail integration is currently "
            "unavailable in public mode."
        )

        return

    telegram_user_id = update.effective_user.id

    try:

        account = await asyncio.to_thread(
            get_google_account,
            telegram_user_id
        )

        if account is None:

            await connect_google(update, context)

            return

        # Check daily Gmail usage limit.
        await asyncio.to_thread(
            consume_usage,
            telegram_user_id,
            "gmail"
        )

        await update.message.chat.send_action(
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            process_gmail_request,
            telegram_user_id,
            request_text or update.message.text
        )

        await send_long_message(
            update,
            result
        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )

    except GoogleReconnectRequired:

        await update.message.reply_text(
            "Your Google authorization has expired "
            "or is no longer valid.\n\n"
            "Use /disconnect confirm and then /connect "
            "to reconnect your account."
        )

    except HttpError as error:

        if error.resp.status in (401, 403):

            await update.message.reply_text(
                "Google denied access. Check your "
                "Google permissions or reconnect your account."
            )

        else:

            await update.message.reply_text(
                "Gmail is temporarily unavailable."
            )

    except Exception as error:

        print(
            "Gmail request error:",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve your Gmail information."
        )


async def handle_calendar(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    request_text: str | None = None
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        await update.message.reply_text(
            "Google Calendar integration is currently "
            "unavailable in public mode."
        )

        return

    telegram_user_id = update.effective_user.id

    try:

        account = await asyncio.to_thread(
            get_google_account,
            telegram_user_id
        )

        if account is None:

            await connect_google(update, context)
            return

        # Check daily Calendar usage limit.
        await asyncio.to_thread(
            consume_usage,
            telegram_user_id,
            "calendar"
        )

        await update.message.chat.send_action(
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            process_calendar_request,
            telegram_user_id,
            request_text or update.message.text
        )

        await send_long_message(
            update,
            result
        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )

    except GoogleReconnectRequired:

        await update.message.reply_text(
            "Your Google authorization has expired "
            "or is no longer valid.\n\n"
            "Use /disconnect confirm and then /connect "
            "to reconnect your account."
        )

    except HttpError as error:

        if error.resp.status in (401, 403):

            await update.message.reply_text(
                "Google denied access. Check your "
                "Google permissions or reconnect your account."
            )

        else:

            await update.message.reply_text(
                "Google Calendar is temporarily unavailable."
            )

    except Exception as error:

        logging.getLogger(__name__).error(
            "Calendar request failed: %s",
            type(error).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve your Calendar information."
        )




async def handle_natural_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message or not update.message.text:
        return

    message = update.message.text.strip()

    if not message:
        return

    # Detect YouTube links.
    first_word = message.split(maxsplit=1)[0]

    is_youtube = False

    try:

        extract_video_id(first_word)

        is_youtube = True

    except ValueError:

        pass

    if is_youtube:

        await handle_youtube(
            update,
            context,
            request_text=message
        )

        return

    # Secured public chat.
        # Detect Google-related requests.
    intent = detect_google_intent(message)

    # Prevent unauthorized public Google access.
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        if intent in {"gmail", "calendar", "multiple_google"}:

            await update.message.reply_text(
                "Google integration is currently "
                "unavailable in public mode."
            )

            return

    # Google integration routing.

    if intent == "multiple_google":

        await update.message.reply_text(
            "Your request involves Gmail and Calendar.\n\n"
            "Please ask about each service separately."
        )

        return

    if intent == "gmail":

        normalized_request = normalize_gmail_request(
            message
        )

        await handle_gmail(
            update,
            context,
            request_text=normalized_request
        )

        return

    if intent == "calendar":

        normalized_request = normalize_calendar_request(
            message
        )

        await handle_calendar(
            update,
            context,
            request_text=normalized_request
        )

        return

    if (
        config.PUBLIC_MODE
        or config.LLM_PROVIDER == "groq"
    ):

        await handle_cloud_general_message(
            update,
            context
        )

        return

    await handle_message(
        update,
        context
    )




async def handle_documents(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    telegram_user_id = update.effective_user.id

    try:

        page = int(context.args[0]) if context.args else 1

        if page < 1 or page > 10000:
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /documents [page number]"
        )
        return

    try:

        documents = await asyncio.to_thread(
            list_documents,
            telegram_user_id,
            10,
            (page - 1) * 10
        )

        if not documents:

            await update.message.reply_text(
                "No documents found on this page."
            )
            return

        lines = [
            f"Your uploaded documents - Page {page}\n"
        ]

        for document in documents:

            size_kb = document["file_size"] / 1024

            lines.append(
                f"ID: {document['document_id']}\n"
                f"File: {document['filename']}\n"
                f"Size: {size_kb:.2f} KB\n"
                f"Chunks: {document['total_chunks']}\n"
                f"Status: {document['status']}\n"
            )

        lines.append(
            "\nCommands:\n"
            "/document <id>\n"
            "/ragdoc <id> <question>\n"
            "/delete_document <id>"
        )

        if len(documents) == 10:

            lines.append(
                f"\nNext page: /documents {page + 1}"
            )

        await send_long_message(
            update,
            "\n".join(lines)
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Document listing failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to list documents."
        )
    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )

async def handle_document_details(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    try:

        if len(context.args or []) != 1:
            raise ValueError()

        document_id = int(context.args[0])

        if not 0 < document_id <= 2**63 - 1:
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /document <id>"
        )
        return

    try:

        document = await asyncio.to_thread(
            get_document_details,
            update.effective_user.id,
            document_id
        )

        if document is None:

            await update.message.reply_text(
                "Document not found."
            )
            return

        size_kb = document["file_size"] / 1024

        created_at = document["created_at"]

        date = (
            created_at.isoformat()
            if created_at else "Unknown"
        )

        answer = (
            "Document Details\n\n"
            f"ID: {document['document_id']}\n"
            f"Filename: {document['filename']}\n"
            f"Type: {document['file_type']}\n"
            f"Size: {size_kb:.2f} KB\n"
            f"Chunks: {document['total_chunks']}\n"
            f"Status: {document['status']}\n"
            f"Uploaded: {date}\n\n"
            "Ask a question:\n"
            f"/ragdoc {document_id} your question\n\n"
            "Summarize:\n"
            f"/ragdoc {document_id} summarize"
        )

        await send_long_message(update, answer)

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Document details failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve document details."
        )


async def handle_ragdoc(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    try:

        if len(context.args or []) < 2:
            raise ValueError()

        document_id = int(context.args[0])

        if not 0 < document_id <= 2**63 - 1:
            raise ValueError()

        question = " ".join(
            context.args[1:]
        ).strip()

        if not question or len(question) > 4000:
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /ragdoc <id> <question>\n\n"
            "Example:\n"
            "/ragdoc 5 summarize"
        )
        return

    telegram_user_id = update.effective_user.id

    try:

        document = await asyncio.to_thread(
            get_document_details,
            telegram_user_id,
            document_id
        )

        if (
            document is None
            or document["status"] != "ready"
        ):

            await update.message.reply_text(
                "Document not found or unavailable."
            )
            return

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            answer_document_question,
            telegram_user_id,
            question,
            document_id
        )

        answer = (
            f"Selected document: "
            f"{document['filename']}\n\n"
            + result["answer"]
        )

        sources = result.get("sources", [])

        if sources:

            answer += "\n\nSources:\n"

            for source in sources:

                reference = (
                    f"[Source {source['id']}] "
                    f"{source['filename']}"
                )

                if source.get("page") is not None:

                    reference += (
                        f" - Page {source['page']}"
                    )

                if source.get("sheet") is not None:

                    reference += (
                        f" - Sheet {source['sheet']}"
                    )

                answer += reference + "\n"

        await send_long_message(
            update,
            answer
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Selected document RAG failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to answer the document question."
        )
    except RateLimitExceeded as exc:

        await update.message.reply_text(
            str(exc)
        )

async def handle_delete_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    args = context.args or []

    try:

        if len(args) not in (1, 2):
            raise ValueError()

        document_id = int(args[0])

        if not 0 < document_id <= 2**63 - 1:
            raise ValueError()

        if len(args) == 2 and args[1] != "confirm":
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /delete_document <id>"
        )
        return

    telegram_user_id = update.effective_user.id

    try:

        document = await asyncio.to_thread(
            get_document_details,
            telegram_user_id,
            document_id
        )

        if document is None:

            await update.message.reply_text(
                "Document not found."
            )
            return

        if len(args) == 1:

            await update.message.reply_text(
                "Delete Document\n\n"
                f"File: {document['filename']}\n"
                f"ID: {document_id}\n\n"
                "This permanently removes the "
                "original file, extracted text "
                "and embeddings.\n\n"
                "To confirm, send:\n"
                f"/delete_document {document_id} confirm"
            )

            return

        deleted = await asyncio.to_thread(
            remove_user_document,
            telegram_user_id,
            document_id
        )

        if deleted:

            await update.message.reply_text(
                "Document deleted successfully.\n\n"
                f"File: {document['filename']}"
            )

        else:

            await update.message.reply_text(
                "Document not found."
            )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Document deletion failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Document deletion could not be "
            "completed. Please retry."
        )


async def handle_cloud_remember(update, context):

    if not is_authorized(update):
        return

    content = " ".join(context.args or []).strip()

    if not content:

        await update.message.reply_text(
            "Usage: /remember <information>\n\n"
            "Example: /remember I prefer Python"
        )
        return

    if len(content) > 2000:

        await update.message.reply_text(
            "Memory must be under 2000 characters."
        )
        return

    try:

        await register_telegram_user(update)

        result = await asyncio.to_thread(
            save_memory,
            update.effective_user.id,
            content
        )

        if result["status"] == "already_exists":

            await update.message.reply_text(
                "This memory is already saved."
            )
            return

        await update.message.reply_text(
            "Memory saved successfully.\n\n"
            f"Memory ID: {result['memory_id']}"
        )

    except Exception:

        await update.message.reply_text(
            "Unable to save memory."
        )


async def handle_cloud_memories(update, context):

    if not is_authorized(update):
        return

    try:

        page = int(context.args[0]) if context.args else 1

        if not 1 <= page <= 10000:
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /memories [page]"
        )
        return

    try:

        memories = await asyncio.to_thread(
            list_memories,
            update.effective_user.id,
            10,
            (page - 1) * 10
        )

        if not memories:

            await update.message.reply_text(
                "No saved memories found on this page."
            )
            return

        lines = [
            f"Your saved memories - Page {page}\n"
        ]

        for memory in memories:

            lines.append(
                f"ID: {memory['memory_id']}\n"
                f"{memory['content']}\n"
            )

        lines.append(
            "Delete a memory: /forget <id>"
        )

        if len(memories) == 10:

            lines.append(
                f"Next page: /memories {page + 1}"
            )

        await send_long_message(
            update,
            "\n".join(lines)
        )

    except Exception:

        await update.message.reply_text(
            "Unable to retrieve memories."
        )


async def handle_cloud_forget(update, context):

    if not is_authorized(update):
        return

    try:

        if len(context.args or []) != 1:
            raise ValueError()

        memory_id = int(context.args[0])

        if not 0 < memory_id <= 2**63 - 1:
            raise ValueError()

    except ValueError:

        await update.message.reply_text(
            "Usage: /forget <memory_id>"
        )
        return

    try:

        deleted = await asyncio.to_thread(
            delete_memory,
            update.effective_user.id,
            memory_id
        )

        await update.message.reply_text(
            "Saved memory deleted."
            if deleted
            else "Memory not found."
        )

    except Exception:

        await update.message.reply_text(
            "Unable to delete memory."
        )


async def handle_cloud_forget_all(update, context):

    if not is_authorized(update):
        return

    if context.args != ["confirm"]:

        await update.message.reply_text(
            "This will delete all your saved memories.\n\n"
            "To confirm:\n"
            "/forget_all confirm"
        )
        return

    try:

        count = await asyncio.to_thread(
            delete_all_memories,
            update.effective_user.id
        )

        await update.message.reply_text(
            f"{count} saved memories deleted."
        )

    except Exception:

        await update.message.reply_text(
            "Unable to delete memories."
        )


async def handle_cloud_reset(update, context):

    if not is_authorized(update):
        return

    if context.args != ["confirm"]:

        await update.message.reply_text(
            "This will clear your cloud conversation "
            "history.\n\n"
            "Saved long-term memories will remain.\n\n"
            "To confirm:\n"
            "/reset confirm"
        )
        return

    try:

        await register_telegram_user(update)

        await asyncio.to_thread(
            reset_conversation,
            update.effective_user.id
        )

        await update.message.reply_text(
            "Cloud conversation history cleared."
        )

    except Exception:

        await update.message.reply_text(
            "Unable to reset conversation."
        )



async def handle_cloud_chat(
    update,
    context,
    request_text=None
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    question = (
        request_text
        if request_text is not None
        else " ".join(context.args or [])
    ).strip()

    if not question or len(question) > 4000:

        await update.message.reply_text(
            "Usage: /chat <question>"
        )
        return

    try:

        await register_telegram_user(update)

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            process_cloud_chat,
            update.effective_user.id,
            question
        )

        await send_long_message(
            update,
            result["answer"]
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Cloud chat failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to process your message."
        )


async def handle_cloud_general_message(
    update,
    context
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    text = (update.message.text or "").strip()

    if not text:
        return

    await handle_cloud_chat(
        update,
        context,
        request_text=text
    )


async def handle_privacy(update, context):

    if not is_authorized(update):
        return

    message = (
        "Personal AI Agent - Privacy Notice\n\n"
        "Data stored:\n"
        "- Telegram account information\n"
        "- Cloud conversation history\n"
        "- Explicitly saved memories\n"
        "- Uploaded documents and embeddings\n"
        "- Encrypted Google authorization tokens\n\n"
        "Cloud services:\n"
        "- Supabase for data storage\n"
        "- Groq for external AI processing\n"
        "- Tavily for internet search\n\n"
        "When external AI processing is enabled, "
        "your questions and relevant conversation, "
        "memory or document context may be sent "
        "to the configured AI provider.\n\n"
        "Gmail and Calendar information is intended "
        "to remain outside external AI processing.\n\n"
        "Privacy commands:\n"
        "/accept - Accept privacy notice\n"
        "/accept cloud - Allow external AI processing\n"
        "/privacy_status - View consent status\n"
        "/revoke_ai - Revoke external AI consent\n"
        "/forget_all - Delete saved memories\n"
        "/reset - Clear cloud chat history\n"
        "/disconnect - Disconnect Google account\n"
        "/delete_document - Delete a document\n\n"
        "Do not upload passwords, API keys or "
        "other confidential credentials."
    )

    await send_long_message(
        update,
        message
    )


async def handle_accept_privacy(update, context):

    if not is_authorized(update):
        return

    args = context.args or []

    if args not in ([], ["cloud"]):

        await update.message.reply_text(
            "Usage: /accept or /accept cloud"
        )
        return

    try:

        await register_telegram_user(update)

        external_ai_allowed = (
            args == ["cloud"]
        )

        await asyncio.to_thread(
            accept_privacy_policy,
            update.effective_user.id,
            external_ai_allowed
        )

        await update.message.reply_text(
            "Privacy notice accepted.\n\n"
            "External AI processing: "
            + (
                "Allowed"
                if external_ai_allowed
                else "Not allowed"
            )
        )

    except Exception:

        await update.message.reply_text(
            "Unable to save privacy preferences."
        )


async def handle_privacy_status(update, context):

    if not is_authorized(update):
        return

    try:

        consent = await asyncio.to_thread(
            get_user_consent,
            update.effective_user.id
        )

        accepted = (
            "Yes" if consent["accepted"] else "No"
        )

        external_ai = (
            "Allowed"
            if consent["external_ai_allowed"]
            else "Not allowed"
        )

        await update.message.reply_text(
            "Privacy Status\n\n"
            f"Privacy notice accepted: {accepted}\n"
            f"External AI processing: {external_ai}"
        )

    except Exception:

        await update.message.reply_text(
            "Unable to retrieve privacy status."
        )



async def handle_revoke_ai(update, context):

    if not is_authorized(update):
        return

    try:

        await asyncio.to_thread(
            revoke_external_ai_consent,
            update.effective_user.id
        )

        await update.message.reply_text(
            "External AI consent revoked.\n\n"
            "Previously transmitted data is not "
            "automatically deleted from external providers."
        )

    except Exception:

        await update.message.reply_text(
            "Unable to update privacy preferences."
        )


async def handle_usage(update, context):

    if not is_authorized(update):
        return

    try:

        await register_telegram_user(update)

        telegram_user_id = (
            update.effective_user.id
        )

        usage = await asyncio.to_thread(
            get_user_usage,
            telegram_user_id
        )

        documents = await asyncio.to_thread(
            get_document_usage,
            telegram_user_id
        )

        lines = [
            "Personal AI Agent - Daily Usage\n"
        ]

        for feature, data in usage.items():

            lines.append(
                f"{feature.capitalize()}: "
                f"{data['used']}/{data['limit']}"
                f" (Remaining: {data['remaining']})"
            )

        lines.extend([
            "\nDocument Storage",
            (
                f"Documents: "
                f"{documents['documents']}/"
                f"{documents['document_limit']}"
            ),
            (
                f"Storage: "
                f"{documents['storage_mb']}/"
                f"{documents['storage_limit_mb']} MB"
            ),
            "\nDaily limits reset at 00:00 UTC."
        ])

        await send_long_message(
            update,
            "\n".join(lines)
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Usage retrieval failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to retrieve usage information."
        )


async def handle_youtube(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    request_text: str | None = None
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    telegram_user_id = update.effective_user.id

    text = (
        request_text or " ".join(context.args or [])
    ).strip()

    if not text:

        await update.message.reply_text(
            "Usage: /youtube <video URL> [question]\n\n"
            "Send a YouTube link to summarize a video."
        )

        return

    parts = text.split(maxsplit=1)

    url = parts[0]

    question = (
        parts[1]
        if len(parts) > 1
        else "Summarize this video."
    )

    try:

        extract_video_id(url)

        await register_telegram_user(update)

        await update.message.chat.send_action(
            action=ChatAction.TYPING
        )

        result = await asyncio.to_thread(
            process_cloud_youtube,
            telegram_user_id,
            url,
            question
        )

        await send_long_message(
            update,
            result
        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(str(exc))

    except PermissionError:

        await update.message.reply_text(
            "YouTube analysis requires external AI consent.\n\n"
            "Read /privacy and use /accept cloud "
            "to enable cloud processing."
        )

    except ValueError as exc:

        await update.message.reply_text(str(exc))

    except Exception as exc:

        logging.getLogger(__name__).error(
            "YouTube analysis failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(
            "Unable to analyze this video. "
            "The transcript may be unavailable "
            "or the service may be temporarily unavailable."
        )


async def handle_help(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    help_text = (
        "Personal AI Agent - Available Commands\n\n"

        "AI Assistant\n"
        "/start - Start the assistant\n"
        "/help - Display available commands\n"
        "/chat <question> - Ask AI a question\n"
        "/search <question> - Search the internet\n"
        "/youtube <URL> - Summarize a YouTube video\n"
        "/youtube <URL> <question> - Ask about a video\n\n"

        "Memory Management\n"
        "/remember <information> - Save information\n"
        "/memories - View saved memories\n"
        "/forget <ID> - Delete a memory\n"
        "/forget_all confirm - Delete all memories\n"
        "/reset confirm - Reset conversation history\n\n"

        "Privacy and Usage\n"
        "/privacy - View privacy policy\n"
        "/accept - Accept privacy policy\n"
        "/accept cloud - Allow external AI processing\n"
        "/privacy_status - View privacy status\n"
        "/revoke_ai - Revoke external AI consent\n"
        "/usage - View daily usage limits\n"

        "/delete_account - View account deletion instructions\n"
        "/delete_account confirm - Delete stored cloud account data\n"
    )

    if not config.PUBLIC_MODE:

        help_text += (
            "\nDocument Management\n"
            "Upload a document to start document analysis.\n"
            "/rag <question> - Ask about a document\n"
            "/documents - View uploaded documents\n"
            "/document <ID> - View document details\n"
            "/ragdoc <ID> <question> - Ask about a specific document\n"
            "/delete_document <ID> confirm - Delete a document\n\n"

            "Google Integration\n"
            "/connect - Connect your Google account\n"
            "/gmail <question> - Retrieve emails\n"
            "/calendar <question> - View calendar events\n"
            "/disconnect confirm - Disconnect Google account\n"
        )

    await send_long_message(update, help_text)



async def handle_delete_account(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not update.message:
        return

    telegram_user_id = update.effective_user.id

    args = context.args or []

    if args != ["confirm"]:

        await update.message.reply_text(

            "Account Deletion Warning\n\n"

            "This will delete your stored cloud data:\n\n"

            "- Conversation history\n"
            "- Saved memories\n"
            "- Uploaded documents\n"
            "- Document embeddings\n"
            "- Stored Google credentials\n"
            "- Privacy preferences\n"
            "- Personal usage records\n\n"

            "Disconnect your Google account first using "
            "/disconnect confirm if connected.\n\n"

            "To confirm, send:\n"
            "/delete_account confirm"

        )

        return

    try:

        await update.message.reply_text(
            "Deleting your stored cloud account data..."
        )

        result = await asyncio.to_thread(
            delete_user_account,
            telegram_user_id
        )

        if result["status"] == "not_found":

            await update.message.reply_text(
                "No stored cloud account was found."
            )

            return

        await update.message.reply_text(

            "Your stored cloud account data "
            "has been deleted.\n\n"

            "This does not delete your Telegram messages, "
            "Google account, legacy local data or provider backups."

        )

    except RateLimitExceeded as exc:

        await update.message.reply_text(str(exc))

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Account deletion failed: %s",
            type(exc).__name__
        )

        await update.message.reply_text(

            "Account deletion could not be completed.\n"
            "Please retry using /delete_account confirm."

        )


async def account_access_guard(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        raise ApplicationHandlerStop

    if not update.effective_message:
        raise ApplicationHandlerStop

    telegram_user_id = update.effective_user.id

    text = (
        update.effective_message.text or ""
    ).strip()

    command = ""

    if text.startswith("/"):

        command = (
            text.split()[0]
            .split("@")[0]
            .lower()
        )

    # Allow privacy information and deletion retries.
    if command in {
        "/delete_account",
        "/privacy",
        "/disconnect"
    }:
        return

    try:

        allowed = await asyncio.to_thread(
            is_account_access_allowed,
            telegram_user_id
        )

    except Exception as exc:

        logging.getLogger(__name__).error(
            "Account verification failed: %s",
            type(exc).__name__
        )

        await update.effective_message.reply_text(
            "Account verification is temporarily unavailable."
        )

        raise ApplicationHandlerStop

    if not allowed:

        await update.effective_message.reply_text(
            "Your account is inactive.\n\n"
            "To complete account deletion, send:\n"
            "/delete_account confirm"
        )

        raise ApplicationHandlerStop



async def public_access_guard(update, context):

    if not is_authorized(update):
        raise ApplicationHandlerStop

    if not config.PUBLIC_MODE:
        return

    message = update.effective_message

    if message is None:
        raise ApplicationHandlerStop

    text = (message.text or "").strip()

    # Allow text and supported document uploads
    if not text and message.document is None:

        await message.reply_text(
            "Only text messages and supported "
            "document uploads are currently available "
            "in public mode."
        )

        raise ApplicationHandlerStop

    command = None

    if text.startswith("/"):

        command = text.split()[0]
        command = command.lstrip("/")
        command = command.split("@", 1)[0].lower()

        if not is_public_command_allowed(command):

            await message.reply_text(
                "This feature is not yet available "
                "in public mode."
            )

            raise ApplicationHandlerStop

    # Privacy and deletion commands remain accessible
    unrestricted_commands = {
        "start",
        "help",
        "privacy",
        "accept",
        "privacy_status",
        "revoke_ai",
        "forget",
        "forget_all",
        "reset",
        "delete_account",
        "disconnect",
        "delete_document"
    }

    if command in unrestricted_commands:
        return

    try:

        consent = await asyncio.to_thread(
            get_user_consent,
            update.effective_user.id
        )

    except Exception:

        await message.reply_text(
            "Unable to verify your privacy preferences."
        )

        raise ApplicationHandlerStop

    if not consent["accepted"]:

        await message.reply_text(
            "Please read /privacy and accept "
            "the privacy notice before continuing."
        )

        raise ApplicationHandlerStop

def build_application():

    if not config.TELEGRAM_BOT_TOKEN:
        raise ValueError(
            "Telegram bot token is missing."
        )

    if not config.PUBLIC_MODE:

        if not str(config.TELEGRAM_ALLOWED_USER_ID).isdigit():

            raise ValueError(
                "Valid Telegram user ID is required "
                "in private mode."
            )

    application = (
        Application.builder()
        .token(config.TELEGRAM_BOT_TOKEN)
        .update_queue(asyncio.Queue(maxsize=100))
        .concurrent_updates(False)
        .build()
    )

    # Basic commands

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("profile", profile)
    )

    application.add_handler(
        CommandHandler("help", handle_help)
)

    # AI agent commands

    application.add_handler(
        CommandHandler("search", handle_search)
    )

    application.add_handler(
        CommandHandler("rag",  handle_rag)
    )

    

    application.add_handler(
        CommandHandler("gmail", handle_gmail)
    )

    application.add_handler(
        CommandHandler("calendar", handle_calendar)
    )


    # Google authentication commands

    application.add_handler(
        CommandHandler("connect", connect_google)
    )

    application.add_handler(
        CommandHandler("confirm_google", confirm_google)
    )

    application.add_handler(
        CommandHandler("google_status", google_status)
    )

    application.add_handler(
        CommandHandler("disconnect", disconnect_google)
    )

    # Memory commands

    application.add_handler(
        CommandHandler("remember", handle_cloud_remember)
    )

    application.add_handler(
        CommandHandler("memories", handle_cloud_memories)
    )

    application.add_handler(
        CommandHandler("forget", handle_cloud_forget)
    )

    application.add_handler(
        CommandHandler("forget_all", handle_cloud_forget_all)
    )

    application.add_handler(
        CommandHandler("reset", handle_cloud_reset)
    )

    application.add_handler(
        CommandHandler("chat", handle_cloud_chat)
    )

    # Multi-agent command

    application.add_handler(
        CommandHandler("multi", handle_message)
    )

    application.add_handler(
    CommandHandler("privacy", handle_privacy)
    )

    application.add_handler(
        CommandHandler("accept", handle_accept_privacy)
    )

    application.add_handler(
        CommandHandler("privacy_status", handle_privacy_status)
    )

    application.add_handler(
        CommandHandler("revoke_ai", handle_revoke_ai)
    )

    application.add_handler(
        CommandHandler("youtube", handle_youtube)
    )

    application.add_handler(
        CommandHandler("usage", handle_usage)
    )

    # Document handler

    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            handle_document
        )
    )

    

    # Voice handler

    application.add_handler(
        MessageHandler(
            filters.VOICE,
            handle_voice
        )
    )

    application.add_handler(
        MessageHandler(
            filters.ALL,
        account_access_guard
        ),
        group=-110
    )

    # General text handler

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_natural_message
        )
    )

    application.add_handler(
    CommandHandler(
        "documents",
        handle_documents
        )
    )

    application.add_handler(
        CommandHandler(
        "document",
        handle_document_details
        )
    )

    application.add_handler(
        CommandHandler(
        "ragdoc",
        handle_ragdoc
        )
    )


    application.add_handler(
        CommandHandler(
        "delete_document",
        handle_delete_document
        )  
    )

    application.add_handler(
        CommandHandler(
        "delete_account",
        handle_delete_account
        )
    )

    

    
    application.add_handler(
        MessageHandler(
            filters.ALL,
            public_access_guard
        ),
        group=-100
    )

    return application


def main():

    application = build_application()

    print("Personal AI Telegram Bot is running...")

    application.run_polling(
        allowed_updates=["message"],
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()

    
