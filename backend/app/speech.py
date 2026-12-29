"""Text to speech. Gemini first when a key is set, gTTS as the backup."""

import base64
import io
import logging
import os

from .models import Language

log = logging.getLogger("civigen")


def _gemini(text: str) -> tuple[bytes, str]:
    from google import genai

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"],
        http_options={"api_version": "v1beta", "timeout": 40000},  # speech needs v1beta
    )
    result = client.interactions.create(
        model=os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"),
        input=text,
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": "Kore"}]},
        store=False,
    )
    return base64.b64decode(result.output_audio.data), "audio/wav"


def _gtts(text: str, language: Language) -> tuple[bytes, str]:
    from gtts import gTTS

    audio = io.BytesIO()
    gTTS(text, lang=language, timeout=15).write_to_fp(audio)
    return audio.getvalue(), "audio/mpeg"


def speak(text: str, language: Language) -> tuple[bytes, str] | None:
    attempts = [lambda: _gtts(text, language)]
    if os.getenv("GEMINI_API_KEY"):
        attempts.insert(0, lambda: _gemini(text))
    for attempt in attempts:
        try:
            audio, kind = attempt()
            if audio:
                return audio, kind
        except Exception as error:
            log.warning("Text to speech failed: %s", type(error).__name__)
    return None
