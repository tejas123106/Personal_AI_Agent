
import asyncio
from pathlib import Path

from backend.config import config
from backend.services.speech_to_text import transcribe_audio
from backend.services.text_to_speech import generate_speech
from backend.services.assistant_service import ask_assistant


async def process_voice_message(
    audio_path: str,
    thread_id: str
):

    transcription = await asyncio.to_thread(
        transcribe_audio,
        audio_path
    )

    user_text = transcription["text"]
    language = transcription["language"]

    response = await ask_assistant(
        message=user_text,
        thread_id=thread_id
    )

    return {
        "transcription": user_text,
        "language": language,
        "language_probability": transcription[
            "language_probability"
        ],
        "answer": response["answer"],
        "intent": response.get("intent", "unknown"),
        "sources": response.get("sources", [])
    }


async def create_voice_response(
    text: str,
    language: str,
    intent: str
):

    if not config.TTS_ENABLED:
        return None

    # Avoid sending private agent responses
    # to an external speech service.
    if intent != "chat":
        return None

    return await generate_speech(
        text=text[:3000],
        language=language
    )


def cleanup_audio(file_path):

    if file_path:
        Path(file_path).unlink(missing_ok=True)
