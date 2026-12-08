"""End-to-end tests of the Streamlit page, using Streamlit's AppTest.

These click through the real app.py; only the outside services are mocked.
"""

from unittest import mock

from conftest import AppDriver, fake_tts_ok, gemini_response

LIMIT_MSG = "free-tier usage limit reached"


def ok(net, google="Bonjour", tts=True):
    net.google.side_effect = None
    net.google.return_value = google
    if tts:
        net.tts.side_effect = fake_tts_ok


def test_page_loads_without_errors(app):
    assert not app.at.exception
    assert app.at.text_area[1].value == "Waiting for translation..."


def test_translation_shows_result_audio_and_history(app, net):
    ok(net)
    app.translate("Hello there")

    assert app.at.text_area[1].value == "Bonjour"
    assert app.state.detected_language == "English"
    assert app.state.engine_used == "Google Translate"
    assert app.captions("Translated by") == ["🤖 Translated by Google Translate"]
    assert len(app.at.get("audio")) == 1
    assert [h["engine"] for h in app.state.history] == ["Google Translate"]


def test_result_survives_unrelated_rerun(app, net):
    ok(net)
    app.translate("Hello there")
    app.at.selectbox[0].select("German").run()

    assert app.at.text_area[1].value == "Bonjour"
    assert len(app.at.get("audio")) == 1


def test_falls_back_and_says_so(app, net):
    net.mymemory.side_effect = None
    net.mymemory.return_value = "Bonjour (MyMemory)"
    net.tts.side_effect = fake_tts_ok
    app.translate("Hello there")  # Google is "down" (network blocked)

    assert app.state.translated == "Bonjour (MyMemory)"
    assert app.captions("Translated by") == [
        "🔁 Translated by MyMemory (Google Translate was unavailable)"
    ]
    assert app.state.history[0]["engine"] == "MyMemory"


def test_all_engines_failing_shows_friendly_error(app):
    app.translate("Hello there")

    assert not app.at.exception
    assert "every translation engine is unavailable" in app.at.error[0].value
    assert app.state.translated == ""
    assert app.state.history == []


def test_tts_failure_offers_browser_voice(app, net):
    ok(net, tts=False)  # gTTS stays "down"
    app.translate("Hello there")

    assert app.state.translated == "Bonjour"
    assert not app.at.error
    assert len(app.at.get("audio")) == 0
    assert len(app.at.get("iframe")) == 1  # the browser-voice button


def test_empty_text_warns(app):
    app.translate("   ")
    assert app.at.warning[0].value == "Please enter some text."


def test_clear_text_resets_result(app, net):
    ok(net)
    app.translate("Hello there")
    app.button("Clear Text").click().run()

    assert app.state.translated == ""
    assert app.state.audio is None
    assert app.state.engine_used == ""


def test_gemini_without_key_warns_and_falls_back(monkeypatch, net):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    ok(net)
    app = AppDriver().translate("Hello there", engine="Gemini AI")

    assert "Gemini AI is not configured" in app.at.warning[0].value
    assert app.state.engine_used == "Google Translate"
    net.gemini.assert_not_called()


def test_identical_requests_are_cached(net):
    ok(net)
    AppDriver().translate("Hello there").translate("Hello there")
    AppDriver().translate("Hello there")  # a second visitor

    assert net.google.call_count == 1
    assert net.tts.call_count == 1


def test_session_limit_blocks_extra_translations(net):
    ok(net)
    with mock.patch("translator.config.SESSION_LIMITS", [(2, 600)]):
        app = AppDriver()
        for text in ["one", "two", "three"]:
            app.translate(text)

    assert "limit of 2 translations every 10 minutes" in app.at.warning[0].value
    assert len(app.state.history) == 2


def test_gemini_limit_is_shared_by_all_visitors(net):
    ok(net, google="GOOGLE")
    net.gemini.side_effect = None
    net.gemini.return_value = gemini_response("GEMINI")

    with mock.patch("translator.config.GEMINI_LIMITS", [(1, 60)]):
        first = AppDriver().translate("First text", engine="Gemini AI")
        second = AppDriver().translate("Second text", engine="Gemini AI")

    assert first.state.translated == "GEMINI"
    assert second.state.translated == "GOOGLE"
    assert second.captions("Translated by") == [
        f"🔁 Translated by Google Translate (Gemini AI's {LIMIT_MSG})"
    ]
    assert net.gemini.call_count == 1
