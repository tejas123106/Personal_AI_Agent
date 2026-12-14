
from pathlib import Path
from threading import Lock

from faster_whisper import WhisperModel
from backend.config import config


whisper_model = None
model_lock = Lock()


def get_whisper_model():

    global whisper_model

    with model_lock:

        if whisper_model is None:

            print("Loading Whisper model...")

            whisper_model = WhisperModel(
                config.WHISPER_MODEL,
                device=config.WHISPER_DEVICE,
                compute_type=config.WHISPER_COMPUTE_TYPE
            )

            print("Whisper model loaded successfully.")

    return whisper_model


def transcribe_audio(audio_path: str):

    if not config.VOICE_ENABLED:

        raise RuntimeError(
            "Voice assistant is disabled."
        )

    file_path = Path(audio_path)

    if not file_path.is_file():

        raise FileNotFoundError(
            "Audio file not found."
        )

    model = get_whisper_model()

    segments, info = model.transcribe(
        str(file_path),
        beam_size=5,
        vad_filter=True,
        task="transcribe"
    )

    text_parts = []

    for segment in segments:

        text_parts.append(
            segment.text.strip()
        )

    text = " ".join(text_parts).strip()

    if not text:

        raise ValueError(
            "No speech detected in the audio."
        )

    return {
        "text": text,
        "language": info.language,
        "language_probability": round(
            info.language_probability, 4
        ),
        "duration": info.duration
    }
