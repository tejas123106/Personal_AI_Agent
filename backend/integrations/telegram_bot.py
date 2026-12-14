
import logging
from pathlib import Path

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes

from uuid import uuid4

from backend.services.voice_service import (
    process_voice_message,
    create_voice_response,
    cleanup_audio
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
def is_authorized(update: Update):

    return (
        update.effective_user is not None
        and update.effective_chat is not None
        and update.effective_chat.type == "private"
        and str(update.effective_user.id)
        == config.TELEGRAM_ALLOWED_USER_ID
    )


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


# Start command
async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    await update.effective_message.reply_text(
        "Welcome to Personal AI Agent!\n\n"
        "I am your personal AI assistant.\n\n"
        "Available features:\n"
        "1. General AI conversations\n"
        "2. Conversation memory\n"
        "3. Document question answering\n"
        "4. Real-time internet search\n"
        "5. YouTube video understanding\n\n"
        "6. Gmail reading and summarization\n"
        "7. Google Calendar assistant\n"
        "Send me a message to get started.\n"
        "Use /help to view commands."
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

    document = update.effective_message.document

    filename = document.file_name or "document"

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        await update.effective_message.reply_text(
            "Unsupported file format.\n"
            "Supported: PDF, DOCX, TXT, CSV, XLSX."
        )

        return

    if (document.file_size or 0) > MAX_FILE_SIZE:

        await update.effective_message.reply_text(
            "Maximum file size is 20 MB."
        )

        return

    await update.effective_message.reply_text(
        "Document received. Processing your file..."
    )

    try:

        telegram_file = await context.bot.get_file(
            document.file_id
        )

        content = await telegram_file.download_as_bytearray()

        if len(content) > MAX_FILE_SIZE:

            await update.effective_message.reply_text(
                "Maximum file size is 20 MB."
            )

            return

        result = await upload_document(
            filename,
            bytes(content),
            get_thread_id(update)
        )

        await update.effective_message.reply_text(
            "Document processed successfully!\n\n"
            f"File: {result['filename']}\n"
            f"Chunks: {result['chunks']}\n\n"
            "You can now ask questions about "
            "this document.\n\n"
            "Example:\n"
            "/rag Explain the main concepts."
        )

    except Exception as e:

        logger.error(
            "Document error: %s",
            type(e).__name__
        )

        await update.effective_message.reply_text(
            "Document processing failed.\n"
            "Please check the backend terminal."
        )


async def handle_voice(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not is_authorized(update):
        return

    if not config.VOICE_ENABLED:

        await update.message.reply_text(
            "Voice assistant is disabled."
        )

        return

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


# Run Telegram bot
def main():

    if not config.TELEGRAM_BOT_TOKEN:

        raise ValueError(
            "Telegram bot token is missing."
        )

    if not config.TELEGRAM_ALLOWED_USER_ID.isdigit():

        raise ValueError(
            "Valid Telegram user ID is required."
        )

    application = (
        Application.builder()
        .token(config.TELEGRAM_BOT_TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("help", help_command)
    )

    application.add_handler(
        CommandHandler("search", handle_message)
    )

    application.add_handler(
        CommandHandler("rag", handle_message)
    )

    application.add_handler(
        CommandHandler("youtube", handle_message)
    )

    application.add_handler(
        CommandHandler("gmail", handle_message)
    )

    application.add_handler(
        CommandHandler("calendar", handle_message)
    )

    application.add_handler(
    CommandHandler("confirm", handle_message)
    )

    application.add_handler(
    CommandHandler("cancel", handle_message)
    )

    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            handle_document
        )
    )

    application.add_handler(
            MessageHandler(
                filters.VOICE,
                handle_voice
            )
        )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("Personal AI Telegram Bot is running...")

    
    application.run_polling(
        allowed_updates=["message"],
        drop_pending_updates=True
    )

    application.add_handler(
    CommandHandler("remember", handle_message)
    )

    application.add_handler(
    CommandHandler("memories", handle_message)
    )

    application.add_handler(
        CommandHandler("multi", handle_message)
    )

    application.add_handler(
    CommandHandler("forget", handle_message)
    )

    application.add_handler(
    CommandHandler("forget_all", handle_message)
    )


if __name__ == "__main__":

    main()
