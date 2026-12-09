"""Streamlit UI for the AI Language Translator.

The translation, detection and speech logic lives in the translator package;
this file only draws the page and keeps per-user state.
"""

import logging
import math
import os

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from translator.browser import (
    BUTTON_HEIGHT_PX,
    audio_player_html,
    browser_speech_html,
    copy_button_html,
)
from translator.config import (
    APP_NAME,
    APP_VERSION,
    CACHE_MAX_ENTRIES,
    CACHE_TTL_SECONDS,
    DEVELOPER,
    GEMINI_LIMITS,
    GEMINI_MODEL,
    LANGUAGES,
    LANGUAGES_BY_NAME,
    MAX_CHARS,
    SESSION_LIMITS,
    SPEECH_CACHE_MAX_ENTRIES,
    language_for_code,
)
from translator.detection import detect_language
from translator.engines import (
    RATE_LIMITED,
    GeminiEngine,
    GoogleEngine,
    MyMemoryEngine,
    TranslationError,
    translate_with_fallback,
)
from translator.limits import RateLimiter
from translator.speech import synthesize_speech

load_dotenv()
logging.basicConfig(level=logging.INFO)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
HISTORY_LIMIT = 10


@st.cache_resource
def get_engines():
    """Create the engines once per server, not on every rerun. The Gemini
    limiter is therefore shared by every visitor."""
    return [
        GoogleEngine(),
        MyMemoryEngine(),
        GeminiEngine(GEMINI_API_KEY, GEMINI_MODEL, limiter=RateLimiter(GEMINI_LIMITS)),
    ]


# Identical requests are answered from memory: no engine call, no quota used.
# Failures raise, and Streamlit never caches an exception.
@st.cache_data(ttl=CACHE_TTL_SECONDS, max_entries=CACHE_MAX_ENTRIES, show_spinner=False)
def cached_translate(text, target_name, preferred, source_code):
    return translate_with_fallback(
        text,
        LANGUAGES_BY_NAME[target_name],
        get_engines(),
        preferred=preferred,
        source_code=source_code,
    )


@st.cache_data(
    ttl=CACHE_TTL_SECONDS,
    max_entries=SPEECH_CACHE_MAX_ENTRIES,
    show_spinner=False,
)
def cached_speech(text, lang_code):
    return synthesize_speech(text, lang_code)


def format_wait(seconds):
    if seconds < 60:
        return f"{math.ceil(seconds)} seconds"
    return f"{math.ceil(seconds / 60)} minutes"


st.set_page_config(page_title="AI Translator", page_icon="🌍")

st.markdown(
    """
<style>

.main {
    padding-top: 1rem;
}

h1 {
    text-align: center;
}

[data-testid="stTextArea"] {
    border-radius: 15px;
}

/* Right-to-left scripts (Arabic, Urdu, Persian): each paragraph takes its
   direction from its own text, so they read and align right-to-left while
   other languages stay left-to-right. */
textarea {
    unicode-bidi: plaintext;
    text-align: start;
}

[data-testid="stSelectbox"] {
    border-radius: 15px;
}

/* All buttons share one size, matching the copy and browser-voice buttons
   (translator/browser.py). Width comes from width="stretch" on each button.
   Descendant selectors also reach buttons that have a tooltip wrapper. */
.stButton button,
.stDownloadButton button {
    border-radius: 10px;
    height: 3em;
}

.stButton button p,
.stDownloadButton button p {
    font-size: 18px;
}

</style>
""",
    unsafe_allow_html=True,
)

DEFAULT_STATE = {
    "history": [],
    "translated": "",
    "result_source": "",  # the text that was translated into `translated`
    "detected_language": "",
    "target_language": "",
    "engine_used": "",
    "fallback_from": "",  # engine the user chose, if a fallback was used
    "audio": None,  # MP3 bytes from gTTS, if it worked
    "audio_lang": "",  # language code for the browser-voice fallback
    "text_area_key": 0,
    "fallback_reason": "",  # why the chosen engine was skipped, if known
    "limiter": RateLimiter(SESSION_LIMITS),  # per-visitor translation limit
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


def clear_result():
    st.session_state.translated = ""
    st.session_state.result_source = ""
    st.session_state.detected_language = ""
    st.session_state.engine_used = ""
    st.session_state.fallback_from = ""
    st.session_state.fallback_reason = ""
    st.session_state.audio = None
    st.session_state.audio_lang = ""


def set_speech(text, lang_code):
    """gTTS audio if possible; otherwise the browser-voice button is shown."""
    st.session_state.audio_lang = lang_code
    try:
        st.session_state.audio = cached_speech(text, lang_code)
    except Exception as error:
        st.session_state.audio = None
        logging.warning("gTTS failed: %s", error)


def can_swap():
    source = st.session_state.detected_language
    return source in LANGUAGES_BY_NAME and source != st.session_state.target_language


def swap_languages():
    """Swap both boxes and both languages, like the swap button in other
    translators. The original text is already the translation back, so no
    engine is called. Runs as a callback, before the widgets are redrawn."""
    old_source_text = st.session_state.result_source
    old_source_lang = st.session_state.detected_language
    old_translation = st.session_state.translated
    old_target_lang = st.session_state.target_language

    text_key = f"source_text_{st.session_state.text_area_key}"
    st.session_state[text_key] = old_translation[:MAX_CHARS]
    st.session_state.target_select = old_source_lang

    st.session_state.translated = old_source_text
    st.session_state.result_source = old_translation
    st.session_state.detected_language = old_target_lang
    st.session_state.target_language = old_source_lang
    st.session_state.engine_used = ""  # nothing was translated this time
    st.session_state.fallback_from = ""
    st.session_state.fallback_reason = ""
    set_speech(old_source_text, LANGUAGES_BY_NAME[old_source_lang].code)


engines = get_engines()
engine_names = [engine.name for engine in engines]

with st.sidebar:
    st.markdown("""
    #  Dashboard
    """)
    st.success("System Online")

    st.markdown("---")

    st.write("### Features")

    with st.expander("📋 View Features"):
        st.write("🌍 Multi-language Support")
        st.write("🔍 Language Detection")
        st.write("⚡ Google Translate Engine")
        st.write("🧠 MyMemory Engine")
        st.write("🤖 Gemini AI Engine")
        st.write("🔁 Automatic Engine Fallback")
        st.write("🔊 Text-to-Speech")
        st.write("📜 Translation History")
        st.write("📋 Copy & ⇄ Swap Languages")
        st.write("📥 Download Translation")
        st.write("### 🌐 Languages Supported")
        st.write(f"**{len(LANGUAGES)} Languages**")

    st.markdown("---")

    st.write("###  Translation History")

    with st.expander("📜 Translation History"):
        for index, item in enumerate(reversed(st.session_state.history), start=1):
            preview = item["source"][:35]

            st.markdown(f"### #{index}")
            st.caption(preview + "...")
            st.caption(f"🌍 {item['language']}")
            st.caption(f"🤖 {item['engine']}")
            st.markdown("---")

    if st.button("🗑 Clear History", width="stretch"):
        st.session_state.history = []
        clear_result()
        st.rerun()

    st.markdown("---")

    st.write("### 👨‍💻 Developer")
    st.write(f" {DEVELOPER}")
    st.write(f"Version {APP_VERSION}")

st.markdown(
    f"""
<h1 style='text-align:center;
color:#4CAF50;'>
🌍 {APP_NAME}
</h1>

<h4 style='text-align:center;
color:gray;'>
Translate Any Language Instantly
</h4>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<p style='text-align:center; color:gray;'>
Translate text instantly into multiple languages using AI-powered translation.
</p>
""",
    unsafe_allow_html=True,
)

source_col, output_col = st.columns(2)

with source_col:
    text = st.text_area(
        "📝Source Text",
        key=f"source_text_{st.session_state.text_area_key}",
        height=180,
        max_chars=MAX_CHARS,
        placeholder="Type or paste text here...",
    )

    st.caption(f"Characters: {len(text)} / {MAX_CHARS}")


target_language = st.selectbox(
    "Select Target Language", list(LANGUAGES_BY_NAME), key="target_select"
)

translation_engine = st.radio(
    "Choose Translation Engine",
    engine_names,
    help="If the chosen engine is unavailable, the app automatically tries the others.",
)

if translation_engine == "Gemini AI" and not GEMINI_API_KEY:
    st.warning(
        "Gemini AI is not configured: set GEMINI_API_KEY in a .env "
        "file (or in your Streamlit Cloud secrets) to use it. "
        "The other engines will be used instead."
    )

translate_btn = st.button("🚀 Translate", width="stretch")

st.info(f"Translating to: {target_language}")


col1, col2 = st.columns(2)

with col1:
    st.metric("Characters", len(text))

with col2:
    st.metric("Words", len(text.split()))


if translate_btn:
    if not text.strip():
        st.warning("Please enter some text.")

    elif len(text) > MAX_CHARS:
        # The text box already stops typing past the limit; this also
        # covers any request that bypasses the box.
        st.error(f"Text is too long: the limit is {MAX_CHARS} characters.")

    elif not st.session_state.limiter.try_acquire():
        max_calls, period = SESSION_LIMITS[0]
        st.warning(
            f"You have reached the limit of {max_calls} translations every "
            f"{period // 60} minutes. Please try again in "
            f"{format_wait(st.session_state.limiter.retry_after())}."
        )

    else:
        target = LANGUAGES_BY_NAME[target_language]

        # Detect first: MyMemory needs to know the source language.
        detected_code = detect_language(text)
        detected = language_for_code(detected_code)

        try:
            with st.spinner("Translating..."):
                result = cached_translate(
                    text,
                    target_language,
                    translation_engine,
                    detected_code,
                )

        except TranslationError as error:
            logging.error("Translation failed: %s", error)
            st.error(
                "Translation failed: every translation engine is unavailable "
                "right now. Please wait a minute and try again."
            )
            with st.expander("Details"):
                st.write(str(error))

        else:
            clear_result()
            st.session_state.translated = result.text
            st.session_state.result_source = text
            st.session_state.target_language = target_language
            st.session_state.engine_used = result.engine
            if result.engine != translation_engine:
                st.session_state.fallback_from = translation_engine
                if (translation_engine, RATE_LIMITED) in result.failures:
                    st.session_state.fallback_reason = RATE_LIMITED

            if detected:
                st.session_state.detected_language = detected.name
            elif detected_code:
                st.session_state.detected_language = detected_code.upper()
            else:
                st.session_state.detected_language = "Unknown"

            st.toast("Translation completed successfully!")

            set_speech(result.text, target.code)

            entry = {
                "source": text,
                "translated": result.text,
                "language": target_language,
                "engine": result.engine,
            }

            if entry not in st.session_state.history:
                st.session_state.history.append(entry)

                if len(st.session_state.history) > HISTORY_LIMIT:
                    st.session_state.history.pop(0)


with output_col:
    if st.session_state.translated:
        st.text_area(
            "📄 Translation",
            value=st.session_state.translated,
            height=180,
            disabled=True,
        )

        if st.session_state.fallback_from:
            reason = (
                f"{st.session_state.fallback_from}'s {st.session_state.fallback_reason}"
                if st.session_state.fallback_reason
                else f"{st.session_state.fallback_from} was unavailable"
            )
            st.caption(f"🔁 Translated by {st.session_state.engine_used} ({reason})")
        elif st.session_state.engine_used:
            st.caption(f"🤖 Translated by {st.session_state.engine_used}")
        else:
            st.caption("⇄ Languages swapped")

        if st.session_state.detected_language:
            colA, colB = st.columns(2)

            with colA:
                st.info(f"🌐 Source: {st.session_state.detected_language}")

            with colB:
                st.info(f"🎯 Target: {st.session_state.target_language}")

        if st.session_state.audio:
            st.html(audio_player_html(st.session_state.audio))
        elif st.session_state.audio_lang:
            components.html(
                browser_speech_html(
                    st.session_state.translated, st.session_state.audio_lang
                ),
                height=BUTTON_HEIGHT_PX,
            )

        col_copy, col_swap = st.columns(2)

        with col_copy:
            components.html(
                copy_button_html(st.session_state.translated),
                height=BUTTON_HEIGHT_PX,
            )

        with col_swap:
            st.button(
                "⇄ Swap",
                on_click=swap_languages,
                disabled=not can_swap(),
                help="Swap the text and the languages. Available when the "
                "source language was detected and is supported.",
                width="stretch",
            )

        col_download, col_clear = st.columns(2)

        with col_download:
            st.download_button(
                label="📥 Download",
                data=st.session_state.translated,
                file_name="translation.txt",
                mime="text/plain",
                width="stretch",
            )

        with col_clear:
            clear_btn = st.button("🗑 Clear", width="stretch")

        if clear_btn:
            clear_result()
            st.session_state.text_area_key += 1
            st.rerun()

    else:
        st.text_area(
            "📄 Translation",
            value="Waiting for translation...",
            height=180,
            disabled=True,
        )


st.markdown(
    f"""
---
<div style='text-align:center; color:gray;'>

👨‍💻 <b>Developed by {DEVELOPER}</b><br>

🌍 {APP_NAME} v{APP_VERSION}<br><br>

© 2026 {DEVELOPER} | MIT License

</div>
""",
    unsafe_allow_html=True,
)
