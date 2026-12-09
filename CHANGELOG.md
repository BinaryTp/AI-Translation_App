# Changelog

## 3.0

### Added
- MyMemory as a third free translation engine.
- Automatic fallback: if the chosen engine fails, the next one is tried, and
  the app shows which engine answered and why.
- 18 more languages (33 in total), including Bengali, Gujarati, Kannada,
  Malayalam, Marathi, Nepali, Punjabi, Tamil, Telugu and Urdu.
- Right-to-left display for Arabic, Urdu and Persian.
- Copy and swap-languages buttons.
- The browser's built-in voice when gTTS is unavailable.
- Free-quota protection: a 3,000-character limit, a per-visitor limit, a
  shared Gemini limit, and caching of identical requests.
- Tests (pytest), linting (ruff), and CI with GitHub Actions.
- Dockerfile and `.env.example`.

### Changed
- Moved from the deprecated `google-generativeai` package to `google-genai`.
- Split the code into a `translator` package; `app.py` is UI only.
- Pinned dependency versions; `requirements.txt` is now UTF-8.
- Gemini's prompt keeps the user's text separate from its instructions, so
  text such as "ignore previous instructions" is translated, not obeyed.

### Fixed
- Audio and the source/target labels disappeared after any click.
- A text-to-speech failure was reported as a translation failure.
- Language detection was random, and short English text was often labelled
  Somali.
- Buttons were not full width and had uneven sizes.

## 2.0

- Gemini AI as a second translation engine.
- Language detection, text-to-speech, translation history and download.
