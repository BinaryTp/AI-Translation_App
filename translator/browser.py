"""Buttons that run in the visitor's browser: copy to clipboard and the
browser's built-in voice. Both are free and need no server call.

Each returns a small HTML page for streamlit.components.v1.html, which shows
it in an iframe. The iframe does not follow Streamlit's light/dark theme, so
the buttons use the app's green accent with white text, readable in both.
"""

import base64
import json

BUTTON_HEIGHT_PX = 54  # matches the app's Streamlit buttons (3em at 18px)


def audio_player_html(mp3_bytes):
    """An <audio> player with the MP3 embedded as a data URI, for st.html.

    st.audio serves the file from Streamlit's media endpoint, which failed on
    the hosted deployment; carrying the sound inside the page avoids that
    request entirely.
    """
    encoded = base64.b64encode(mp3_bytes).decode("ascii")
    return (
        '<audio controls preload="auto" style="width: 100%" '
        f'src="data:audio/mpeg;base64,{encoded}"></audio>'
    )


def _js_string(value):
    """A JavaScript string literal that is safe inside a <script> tag:
    json.dumps quotes and escapes it, and escaping "</" stops the text from
    closing the tag early."""
    return json.dumps(value).replace("</", "<\\/")


def _button_page(label, script):
    return f"""
<style>
  body {{ margin: 0; }}
  button {{
    width: 100%; height: {BUTTON_HEIGHT_PX}px; border: none;
    border-radius: 10px; background: #4CAF50; color: #fff;
    font-size: 18px; font-family: "Source Sans Pro", sans-serif;
    cursor: pointer;
  }}
  button:hover {{ background: #43A047; }}
  button:disabled {{ background: #9E9E9E; cursor: default; }}
</style>
<button id="action">{label}</button>
<script>
const button = document.getElementById("action");
{script}
</script>
"""


def copy_button_html(text):
    """A button that copies text to the clipboard."""
    script = f"""
const text = {_js_string(text)};
function done(label) {{
  button.textContent = label;
  setTimeout(() => (button.textContent = "📋 Copy"), 1500);
}}
function legacyCopy() {{
  const area = document.createElement("textarea");
  area.value = text;
  document.body.appendChild(area);
  area.select();
  const ok = document.execCommand("copy");
  area.remove();
  done(ok ? "✅ Copied!" : "❌ Copy failed");
}}
button.onclick = () => {{
  if (navigator.clipboard) {{
    navigator.clipboard.writeText(text).then(() => done("✅ Copied!"), legacyCopy);
  }} else {{
    legacyCopy();
  }}
}};
"""
    return _button_page("📋 Copy", script)


def browser_speech_html(text, lang_code):
    """A button that reads text aloud with the browser's built-in voice
    (Web Speech API), used when gTTS is unavailable."""
    script = f"""
if (!("speechSynthesis" in window)) {{
  button.disabled = true;
  button.textContent = "Speech not supported in this browser";
}} else {{
  button.onclick = () => {{
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance({_js_string(text)});
    utterance.lang = {_js_string(lang_code)};
    window.speechSynthesis.speak(utterance);
  }};
}}
"""
    return _button_page("🔊 Listen (browser voice)", script)
