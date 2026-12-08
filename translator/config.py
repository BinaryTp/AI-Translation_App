"""App-wide settings: version, supported languages and model names."""

from dataclasses import dataclass

APP_NAME = "AI Language Translator"
APP_VERSION = "2.0"
DEVELOPER = "Tushar Patel"

GEMINI_MODEL = "gemini-2.5-flash"


@dataclass(frozen=True)
class Language:
    name: str            # shown in the UI, e.g. "Chinese"
    code: str            # Google Translate / gTTS / browser code, e.g. "zh-CN"
    mymemory_code: str   # MyMemory needs a regional code, e.g. "zh-CN"


LANGUAGES = [
    Language("English", "en", "en-GB"),
    Language("Hindi", "hi", "hi-IN"),
    Language("French", "fr", "fr-FR"),
    Language("German", "de", "de-DE"),
    Language("Spanish", "es", "es-ES"),
    Language("Japanese", "ja", "ja-JP"),
    Language("Chinese", "zh-CN", "zh-CN"),
    Language("Russian", "ru", "ru-RU"),
    Language("Arabic", "ar", "ar-SA"),
    Language("Korean", "ko", "ko-KR"),
    Language("Italian", "it", "it-IT"),
    Language("Portuguese", "pt", "pt-PT"),
    Language("Turkish", "tr", "tr-TR"),
    Language("Dutch", "nl", "nl-NL"),
    Language("Greek", "el", "el-GR"),
]

LANGUAGES_BY_NAME = {lang.name: lang for lang in LANGUAGES}
_LANGUAGES_BY_CODE = {lang.code.lower(): lang for lang in LANGUAGES}


def language_for_code(code):
    """Find a supported language by code (case-insensitive), or None."""
    if not code:
        return None
    return _LANGUAGES_BY_CODE.get(code.lower())
