# 🌍 AI Powered Multi-Engine Language Translator

A multi-engine translation web app built with Python and Streamlit.
It translates between 33 languages, reads translations aloud, and keeps
working when a translation service goes down by falling back to another one.

[![CI](https://github.com/BinaryTp/AI-Translation_App/actions/workflows/ci.yml/badge.svg)](https://github.com/BinaryTp/AI-Translation_App/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Live demo:** https://ai-translationapp-rdg9i9ehbtnonwp2qfk4al.streamlit.app

![Screenshot of the app translating English into Arabic](docs/screenshot.png)

## ✨ Features

- **Three translation engines:** Google Translate, MyMemory and Gemini AI
- **Automatic fallback:** if the chosen engine fails, the next one is tried,
  and the app tells you which engine answered
- **33 languages**, including 10 Indian languages, with automatic source
  language detection
- **Right-to-left support** for Arabic, Urdu and Persian
- **Text-to-speech** with gTTS, falling back to the browser's built-in voice
- **Copy, swap languages, download** and a translation history
- **Light and dark mode**, following your system setting

## 🧠 How it works

```mermaid
flowchart LR
    A[Your text] --> B[Detect language]
    B --> C{Cached?}
    C -- yes --> R[Translation]
    C -- no --> D[Chosen engine]
    D -- fails --> E[Next engine]
    E -- fails --> F[Last engine]
    D & E & F -- succeeds --> R
    F -- fails --> X[Friendly error]
```

1. The source language is detected with `langdetect`.
2. The engine you chose is tried first; if it fails, is not configured or
   has hit its usage limit, the others are tried in order.
3. The result is cached, so the same request never calls an engine twice.
4. gTTS turns the translation into audio; if it fails, the browser reads it
   aloud instead.

### Project structure

```
app.py                  Streamlit UI only
translator/
  config.py             languages, limits and version: the settings to edit
  engines.py            the three engines and the fallback chain
  detection.py          source-language detection
  speech.py             gTTS text-to-speech
  browser.py            copy and browser-voice buttons (run in the browser)
  limits.py             rate limiter
tests/                  pytest suite (all outside services mocked)
```

## 🧪 Development

```bash
pip install -r requirements-dev.txt

pytest              # run the tests
ruff check .        # lint
ruff format .       # format
```

The tests mock every outside service, so they are fast and need no API key.
GitHub Actions runs linting and the tests on Python
3.11, 3.12 and 3.13 for every push and pull request.

## ⚠️ Known limitations

- **Engines can be rate-limited without notice.** Google Translate
  (through `deep-translator`) and gTTS use Google's public web endpoints,
  not official APIs. The fallback chain handles this, but it can't help if
  every engine is down at once.
- **Very short text** (one or two words) can be detected as the wrong
  language. That affects the "Source" label and swap, not the translation.
- **History is per session** and disappears when the page is refreshed.

## 🎯 Roadmap

- Voice input
- Side-by-side comparison of engines
- PDF and image (OCR) translation

## 👨‍💻 Developer

Tushar Patel. See [CHANGELOG.md](CHANGELOG.md) for what changed in each
version.

## 📄 License

[MIT](LICENSE)
