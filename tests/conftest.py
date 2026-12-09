"""Shared test setup.

Every test runs with the network blocked: the Google, MyMemory, Gemini and
gTTS calls are replaced by mocks that fail unless a test says otherwise.
Tests are therefore fast, free, and never use a real API quota.
"""

from types import SimpleNamespace
from unittest import mock

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest


def _network_disabled(*args, **kwargs):
    raise RuntimeError("network access is disabled in tests")


@pytest.fixture(autouse=True)
def net(monkeypatch):
    """Mocks for every outside service. Set .return_value or .side_effect
    on them in a test to simulate a response."""
    # A fake key makes Gemini "configured"; load_dotenv never overrides it.
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    targets = {
        "google": "deep_translator.GoogleTranslator.translate",
        "mymemory": "deep_translator.MyMemoryTranslator.translate",
        "gemini": "google.genai.models.Models.generate_content",
        "tts": "gtts.gTTS.write_to_fp",
    }
    patches = {
        name: mock.patch(target, side_effect=_network_disabled)
        for name, target in targets.items()
    }
    mocks = {name: patch.start() for name, patch in patches.items()}
    yield SimpleNamespace(**mocks)
    for patch in patches.values():
        patch.stop()


@pytest.fixture(autouse=True)
def clear_streamlit_caches():
    """Cached translations and engines must not leak between tests."""
    st.cache_data.clear()
    st.cache_resource.clear()
    yield


def gemini_response(text):
    """A fake Gemini API response whose .text is text."""
    return SimpleNamespace(text=text)


def fake_tts_ok(fp):
    fp.write(b"ID3-fake-mp3")


class AppDriver:
    """Small helper to use the Streamlit app the way a visitor would."""

    def __init__(self):
        self.at = AppTest.from_file("app.py", default_timeout=30).run()

    def translate(self, text, engine="Google Translate", language="French"):
        self.at.text_area[0].input(text).run()
        self.at.selectbox[0].select(language).run()
        self.at.radio[0].set_value(engine).run()
        self.button("Translate").click().run()
        return self

    def button(self, label):
        """The button whose label is label (ignoring its emoji), or else the
        first one containing it. Exact first: "Clear" vs "Clear History"."""
        buttons = list(self.at.button)
        for b in buttons:
            if b.label.split(" ", 1)[-1] == label:
                return b
        return next(b for b in buttons if label in b.label)

    @property
    def state(self):
        return self.at.session_state

    def captions(self, containing=""):
        return [c.value for c in self.at.caption if containing in c.value]


@pytest.fixture
def app():
    return AppDriver()
