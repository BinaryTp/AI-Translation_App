"""Text-to-speech: gTTS audio, with the browser's own voice as a free fallback."""

import json
from io import BytesIO

from gtts import gTTS


def synthesize_speech(text, lang_code):
    """Return MP3 bytes for text. Raises if gTTS is unavailable."""
    buffer = BytesIO()
    gTTS(text=text, lang=lang_code).write_to_fp(buffer)
    return buffer.getvalue()


def browser_speech_html(text, lang_code):
    """HTML for a button that reads text aloud with the browser's built-in
    voice (Web Speech API). Runs on the user's device: free, no server call."""
    # json.dumps makes a safe JS string; escaping "</" stops the text from
    # closing the <script> tag early.
    js_text = json.dumps(text).replace("</", "<\\/")
    js_lang = json.dumps(lang_code)
    return f"""
<button id="speak" style="width:100%;padding:0.6em;border-radius:10px;
  border:1px solid #888;background:transparent;color:inherit;
  font-size:16px;cursor:pointer;font-family:sans-serif;">
  🔊 Listen (browser voice)
</button>
<script>
const button = document.getElementById("speak");
if (!("speechSynthesis" in window)) {{
  button.disabled = true;
  button.textContent = "Speech is not supported in this browser";
}} else {{
  button.onclick = () => {{
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance({js_text});
    utterance.lang = {js_lang};
    window.speechSynthesis.speak(utterance);
  }};
}}
</script>
"""
