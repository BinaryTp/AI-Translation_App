"""Source-language detection."""

from langdetect import DetectorFactory, LangDetectException, detect_langs

from .config import language_for_code

# langdetect is random by default, so the same text could be detected as
# different languages on different runs. A fixed seed makes it repeatable.
DetectorFactory.seed = 0


def detect_language(text):
    """Return the detected language code (e.g. "en", "zh-cn"), or None.

    On short text langdetect often ranks an unlikely language first
    ("Hello, how are you today?" -> Somali 0.57, English 0.29). Since the app
    supports a fixed set of languages, the most likely *supported* candidate
    wins; the top guess is used only when no candidate is supported.
    """
    try:
        candidates = detect_langs(text)  # sorted, most likely first
    except LangDetectException:
        return None

    for candidate in candidates:
        if language_for_code(candidate.lang):
            return candidate.lang
    return candidates[0].lang if candidates else None
