
from pathlib import Path
from uuid import uuid4

import edge_tts

from backend.config import config

LANGUAGE_VOICES = {
    "en": "en-IN-PrabhatNeural",
    "kn": "kn-IN-GaganNeural",
    "hi": "hi-IN-MadhurNeural",
    "ta": "ta-IN-ValluvarNeural",
    "te": "te-IN-MohanNeural"
}

def get_voice(language: str = "en"):

    return LANGUAGE_VOICES.get(
        language,
        config.TTS_VOICE
    )

async def generate_speech(
    text: str,
    language: str = "en"
):

    if not config.TTS_ENABLED:

        raise RuntimeError(
            "Text-to-Speech is disabled."
        )

    if not text.strip():

        raise ValueError(
            "Text cannot be empty."
        )

    audio_directory = Path(
        config.AUDIO_STORAGE_PATH
    )

    audio_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = audio_directory / (
        f"response_{uuid4().hex}.mp3"
    )

    voice = get_voice(language)

    try:

        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=config.TTS_RATE,
            volume=config.TTS_VOLUME
        )

        await communicate.save(
            str(output_path)
        )

        return str(output_path)

    except Exception:

        output_path.unlink(missing_ok=True)

        raise