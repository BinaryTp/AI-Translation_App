import pytest
from conftest import fake_tts_ok

from translator.detection import detect_language
from translator.speech import browser_speech_html, synthesize_speech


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


def test_browser_speech_escapes_script_tags():
    html = browser_speech_html('</script><script>alert("x")</script>', "fr")
    # Only the component's own closing tag may appear.
    assert html.count("</script>") == 1
    assert '"fr"' in html
