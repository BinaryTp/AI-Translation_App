"""Text-to-speech with gTTS. If it fails, the app offers the browser's own
voice instead (see translator.browser)."""

from io import BytesIO

from gtts import gTTS


def synthesize_speech(text, lang_code):
    """Return MP3 bytes for text. Raises if gTTS is unavailable."""
    buffer = BytesIO()
    gTTS(text=text, lang=lang_code).write_to_fp(buffer)
    return buffer.getvalue()
