import pytest
from conftest import fake_tts_ok

from translator.browser import (
    audio_player_html,
    browser_speech_html,
    copy_button_html,
)
from translator.detection import detect_language
from translator.speech import synthesize_speech


@pytest.mark.parametrize(
    "text, expected",
    [
        # Short English that langdetect ranks as Somali first: the supported
        # candidate (English) must win.
        ("Hello, how are you today?", "en"),
        ("Bonjour, comment allez-vous ?", "fr"),
        ("नमस्ते, आप कैसे हैं?", "hi"),
        ("你好，你今天怎么样？", "zh-cn"),
        # Unsupported language with no supported candidate: top guess is kept.
        ("Dzień dobry, jak się masz dzisiaj?", "pl"),
    ],
)
def test_detect_language(text, expected):
    assert detect_language(text) == expected


@pytest.mark.parametrize("text", ["", "   ", "12345"])
def test_detect_language_returns_none_without_letters(text):
    assert detect_language(text) is None


def test_detection_is_repeatable():
    results = {detect_language("Hello, how are you today?") for _ in range(20)}
    assert results == {"en"}


def test_synthesize_speech_returns_mp3_bytes(net):
    net.tts.side_effect = fake_tts_ok
    assert synthesize_speech("Bonjour", "fr") == b"ID3-fake-mp3"


def test_synthesize_speech_raises_when_gtts_fails(net):
    with pytest.raises(RuntimeError):
        synthesize_speech("Bonjour", "fr")


@pytest.mark.parametrize(
    "make_html",
    [lambda t: browser_speech_html(t, "fr"), copy_button_html],
    ids=["speech", "copy"],
)
def test_browser_buttons_escape_script_tags(make_html):
    html = make_html('</script><script>alert("x")</script>')
    # Only the component's own closing tag may appear.
    assert html.count("</script>") == 1


def test_browser_speech_sets_language():
    assert 'utterance.lang = "fr"' in browser_speech_html("Bonjour", "fr")


def test_audio_player_embeds_mp3_as_data_uri():
    html = audio_player_html(b"ID3fake-mp3")
    assert html.startswith("<audio controls")
    assert 'src="data:audio/mpeg;base64,SUQzZmFrZS1tcDM="' in html
