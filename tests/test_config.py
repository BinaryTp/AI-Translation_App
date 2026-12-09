"""The language list must only contain codes every service understands,
so a typo in config.py fails here instead of in front of a user."""

from deep_translator.constants import (
    GOOGLE_LANGUAGES_TO_CODES,
    MY_MEMORY_LANGUAGES_TO_CODES,
)
from langdetect import detector_factory

from translator.config import LANGUAGES, LANGUAGES_BY_NAME, language_for_code


def test_names_and_codes_are_unique():
    assert len({lang.name for lang in LANGUAGES}) == len(LANGUAGES)
    assert len({lang.code.lower() for lang in LANGUAGES}) == len(LANGUAGES)


def test_english_is_the_default_target():
    assert LANGUAGES[0].name == "English"
    assert next(iter(LANGUAGES_BY_NAME)) == "English"


def test_codes_are_supported_by_google():
    google_codes = set(GOOGLE_LANGUAGES_TO_CODES.values())
    assert [lang.code for lang in LANGUAGES if lang.code not in google_codes] == []


def test_codes_are_supported_by_mymemory():
    mymemory_codes = set(MY_MEMORY_LANGUAGES_TO_CODES.values())
    unsupported = [
        lang.mymemory_code
        for lang in LANGUAGES
        if lang.mymemory_code not in mymemory_codes
    ]
    assert unsupported == []


def test_codes_can_be_detected():
    detector_factory.init_factory()  # loads langdetect's language profiles
    detectable = set(detector_factory._factory.langlist)  # e.g. "en", "zh-cn"
    assert [
        lang.code for lang in LANGUAGES if lang.code.lower() not in detectable
    ] == []


def test_language_for_code_is_case_insensitive():
    assert language_for_code("zh-cn").name == "Chinese"
    assert language_for_code("ZH-CN").name == "Chinese"
    assert language_for_code("xx") is None
    assert language_for_code(None) is None
