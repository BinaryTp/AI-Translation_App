"""App-wide settings: version, supported languages and model names."""

from dataclasses import dataclass

APP_NAME = "AI Language Translator"
APP_VERSION = "3.0"
DEVELOPER = "Tushar Patel"

GEMINI_MODEL = "gemini-2.5-flash"

# --- Free-quota protection -------------------------------------------------
# Longest text accepted. Google Translate (via deep-translator) rejects
# 5000+ characters, so this stays safely below that.
MAX_CHARS = 3000

# Per browser session: at most 20 translations every 10 minutes.
SESSION_LIMITS = [(20, 10 * 60)]

# Server-wide, shared by every visitor, so nobody can use up your Gemini
# free tier: (max_calls, period_seconds). Keep these at or below the limits
# shown for your key in Google AI Studio. Over the limit, the app simply
# uses the other engines.
GEMINI_LIMITS = [(5, 60), (100, 24 * 60 * 60)]

# How long identical translations are served from memory instead of
# calling an engine again.
CACHE_TTL_SECONDS = 24 * 60 * 60
CACHE_MAX_ENTRIES = 1000
# Audio is much bigger than text (up to ~1-2 MB per clip), so keep fewer.
SPEECH_CACHE_MAX_ENTRIES = 100


@dataclass(frozen=True)
class Language:
    name: str  # shown in the UI, e.g. "Chinese"
    code: str  # Google Translate / gTTS / browser code, e.g. "zh-CN"
    mymemory_code: str  # MyMemory needs a regional code, e.g. "zh-CN"


# English first (the default target), then alphabetical. Every language here
# must be supported by Google Translate, MyMemory and langdetect; the tests
# check this. gTTS is optional: without a gTTS voice (e.g. Persian) the app
# uses the browser's voice instead.
LANGUAGES = [
    Language("English", "en", "en-GB"),
    Language("Arabic", "ar", "ar-SA"),
    Language("Bengali", "bn", "bn-IN"),
    Language("Chinese", "zh-CN", "zh-CN"),
    Language("Dutch", "nl", "nl-NL"),
    Language("French", "fr", "fr-FR"),
    Language("German", "de", "de-DE"),
    Language("Greek", "el", "el-GR"),
    Language("Gujarati", "gu", "gu-IN"),
    Language("Hindi", "hi", "hi-IN"),
    Language("Indonesian", "id", "id-ID"),
    Language("Italian", "it", "it-IT"),
    Language("Japanese", "ja", "ja-JP"),
    Language("Kannada", "kn", "kn-IN"),
    Language("Korean", "ko", "ko-KR"),
    Language("Malayalam", "ml", "ml-IN"),
    Language("Marathi", "mr", "mr-IN"),
    Language("Nepali", "ne", "ne-NP"),
    Language("Persian", "fa", "fa-IR"),
    Language("Polish", "pl", "pl-PL"),
    Language("Portuguese", "pt", "pt-PT"),
    Language("Punjabi", "pa", "pa-IN"),
    Language("Russian", "ru", "ru-RU"),
    Language("Spanish", "es", "es-ES"),
    Language("Swahili", "sw", "sw-KE"),
    Language("Swedish", "sv", "sv-SE"),
    Language("Tamil", "ta", "ta-IN"),
    Language("Telugu", "te", "te-IN"),
    Language("Thai", "th", "th-TH"),
    Language("Turkish", "tr", "tr-TR"),
    Language("Ukrainian", "uk", "uk-UA"),
    Language("Urdu", "ur", "ur-PK"),
    Language("Vietnamese", "vi", "vi-VN"),
]

LANGUAGES_BY_NAME = {lang.name: lang for lang in LANGUAGES}
_LANGUAGES_BY_CODE = {lang.code.lower(): lang for lang in LANGUAGES}


def language_for_code(code):
    """Find a supported language by code (case-insensitive), or None."""
    if not code:
        return None
    return _LANGUAGES_BY_CODE.get(code.lower())
