# 🌐 LinguaFlow AI — Enterprise Language Translation Application

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B.svg)](https://streamlit.io/)
[![Requests](https://img.shields.io/badge/Requests-2.34.2-2CA5E0.svg)](https://requests.readthedocs.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-grade, RESTful Language Translation platform built for the **CodeAlpha Artificial Intelligence Internship** (November 10 – December 10, 2026).

LinguaFlow AI delivers reliable, multi-lingual text translation across 12 major world languages, featuring automatic source language detection, persistent translation history, and a flexible Provider-Pattern API architecture supporting **Google Cloud Translation API (v2)**, **MyMemory REST Translation API**, and an offline **Simulated Mock Provider**.

---

## 📑 Table of Contents
- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Supported Languages](#-supported-languages)
- [Technology Stack](#-technology-stack)
- [Project Directory Structure](#-project-directory-structure)
- [API Configuration & Setup](#-api-configuration--setup)
- [Installation & Environment Setup](#-installation--environment-setup)
- [How to Run the Application](#-how-to-run-the-application)
- [Automated Testing](#-automated-testing)
- [Technical Architecture & Deep Dive](#-technical-architecture--deep-dive)
- [Technical Interview Q&A](#-technical-interview-qa)
- [Future Improvements](#-future-improvements)
- [Author & Acknowledgments](#-author--acknowledgments)

---

## 🌟 Project Overview

In globalized digital systems, cross-lingual communication requires robust, fault-tolerant translation services that go beyond naive dictionary scripts. Real-world applications demand:
1. **Network Resilience:** Request timeout management, exponential backoff, rate limit throttling, and graceful error recovery.
2. **Provider Decoupling:** The ability to seamlessly switch between commercial translation backends (Google Cloud), free community APIs (MyMemory), and offline mock simulators without touching UI code.
3. **Data Integrity:** Strict input sanitization, ISO 639-1 language validation, and persistent transaction history.

**LinguaFlow AI** embodies these engineering best practices in a modular, tested Python 3.13 application.

---

## ✨ Key Features

- **Multi-Provider Architecture:**
  - **MyMemory API:** Zero-credential, high-availability public translation memory supporting automatic language detection.
  - **Google Cloud Translation Basic (v2):** Enterprise-grade neural machine translation with secure API key authentication.
  - **Simulated Mock Provider:** Deterministic offline fallback for development and unit testing without network dependencies.
- **Dynamic Language Detection:**
  - Select `✨ Auto Detect` to infer the source language automatically.
  - Visual badges display the detected source language and provider status.
- **12 Verified Major Languages:**
  - Arabic (`ar`), Chinese (`zh`), English (`en`), French (`fr`), German (`de`), Italian (`it`), Japanese (`ja`), Malay (`ms`), Portuguese (`pt`), Russian (`ru`), Spanish (`es`), and Turkish (`tr`).
- **Interactive UI / UX:**
  - One-click source/target language swapping (`⇄`).
  - Real-time character counter with configurable length enforcement (up to 5,000 characters).
  - Quick-copy translation output drawer.
  - Quick-sample translation pills in the sidebar.
- **Persistent Translation History:**
  - Automatic JSON-backed history logging with timestamps, character counts, and provider tags.
  - Delete individual history items or clear the entire history log in one click.

---

## 🏛️ System Architecture

```text
                           User Interaction (Streamlit UI)
                                        │
                                        ▼
             ┌───────────────────────────────────────────────────────┐
             │ 1. InputValidator (Length, Null-check, Language Pairs) │
             └───────────────────────────────────────────────────────┘
                                        │
                                        ▼
             ┌───────────────────────────────────────────────────────┐
             │ 2. TranslationService (Business Logic Coordinator)     │
             └───────────────────────────────────────────────────────┘
                                        │
                                        ▼
             ┌───────────────────────────────────────────────────────┐
             │ 3. BaseTranslationProvider (Abstract Interface)        │
             ├──────────────────────────┬────────────────────────────┤
             │                          │                            │
             ▼                          ▼                            ▼
┌─────────────────────────┐┌────────────────────────┐┌────────────────────────┐
│ MyMemoryProvider (REST) ││ GoogleCloudProvider(v2)││ MockProvider (Offline) │
└─────────────────────────┘└────────────────────────┘└────────────────────────┘
                                        │
                                        ▼
             ┌───────────────────────────────────────────────────────┐
             │ 4. Standardized TranslationResult                     │
             │    - source_text, translated_text, detected_language  │
             └───────────────────────────────────────────────────────┘
                                        │
                                        ▼
             ┌───────────────────────────────────────────────────────┐
             │ 5. HistoryManager (JSON-based persistence)            │
             └───────────────────────────────────────────────────────┘
```

---

## 🌍 Supported Languages (ISO 639-1)

| Code | Language Name | Native Representation | Auto-Detect Supported |
|---|---|---|:---:|
| `ar` | Arabic | العربية | ✅ |
| `zh` | Chinese | 中文 | ✅ |
| `en` | English | English | ✅ |
| `fr` | French | Français | ✅ |
| `de` | German | Deutsch | ✅ |
| `it` | Italian | Italiano | ✅ |
| `ja` | Japanese | 日本語 | ✅ |
| `ms` | Malay | Bahasa Melayu | ✅ |
| `pt` | Portuguese | Português | ✅ |
| `ru` | Russian | Русский | ✅ |
| `es` | Spanish | Español | ✅ |
| `tr` | Turkish | Türkçe | ✅ |

---

## 🛠️ Technology Stack

| Layer | Component | Version | Purpose |
|---|---|---|---|
| Runtime | **Python** | 3.13.7 | Base programming runtime |
| Web Dashboard | **Streamlit** | 1.67.0 | Reactive web interface, session state management |
| HTTP Client | **Requests** | 2.34.2 | RESTful HTTP calls with timeouts and error handling |
| Environment | **python-dotenv** | 1.2.4 | Twelve-Factor secure credential configuration |
| Persistence | **JSON** | Native | Safe serialization for translation history |
| Test Suite | **Pytest** | 9.2.0 | Automated unit and integration testing |

---

## 📁 Project Directory Structure

```text
LinguaFlow_AI/
├── config/
│   ├── __init__.py             # Config package exports
│   └── settings.py             # Global constants, supported languages, env loader
├── services/
│   ├── __init__.py             # Services package exports
│   ├── api_provider.py         # Provider abstraction (Base, MyMemory, Google, Mock)
│   ├── language_service.py     # Language code catalog and lookup services
│   └── translation_service.py  # Business logic coordinator
├── utils/
│   ├── __init__.py             # Utils package exports
│   ├── validators.py           # Input text and language pair validation
│   └── history_manager.py      # JSON history logging, deletion, and purging
├── assets/
│   └── styles.css              # Custom responsive modern CSS theme
├── data/
│   └── history.json            # Persistent translation log storage
├── tests/
│   ├── test_validators.py      # Tests for InputValidator & LanguageService
│   ├── test_history.py         # Tests for HistoryManager operations
│   └── test_translation.py     # Tests for API providers, mocking & orchestrator
├── docs/
│   └── TECHNICAL_DOCUMENTATION.md # Detailed architectural & networking reference
├── app.py                      # Main Streamlit web application
├── requirements.txt            # Dependency definitions
├── .env.example                # Sample environment configuration
├── .env                        # Local environment configuration (untracked)
├── .gitignore                  # Git exclusions for secrets, venv, and caches
└── README.md                   # Complete project documentation
```

---

## 🔑 API Configuration & Setup

### Option A: Out-of-the-Box (MyMemory Free API)
No configuration required! LinguaFlow AI defaults to **MyMemory API**, allowing immediate translations up to 5,000 characters per request.
- *Optional:* Add your email in `.env` (`MYMEMORY_EMAIL=you@example.com`) to unlock higher daily volume (up to 50,000 chars/day).

### Option B: Google Cloud Translation API (v2)
1. Navigate to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project and enable the **Cloud Translation API**.
3. Generate an API Key under **APIs & Services > Credentials**.
4. In `LinguaFlow_AI/.env`:
   ```env
   TRANSLATION_PROVIDER=google
   GOOGLE_TRANSLATE_API_KEY=AIzaSyYourActualKeyHere
   ```
   *(Or enter the key directly in the Streamlit sidebar during runtime — it remains stored only in transient session memory).*

### Option C: Simulated Mock Provider (Offline Development)
Set `TRANSLATION_PROVIDER=mock` in `.env` or select **Simulated Mock Provider** in the UI sidebar to test translations with zero network requirements.

---

## 🚀 Installation & Environment Setup

### 1. Navigate to Project Directory
```powershell
cd LinguaFlow_AI
```

### 2. Activate Virtual Environment
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  .\venv\Scripts\activate.bat
  ```
- **Linux / macOS:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

---

## 💻 How to Run the Application

Launch the Streamlit dashboard:

```powershell
streamlit run app.py
```
*(Or without activating venv: `.\venv\Scripts\streamlit.exe run app.py`)*

Open your browser to the local URL (typically `http://localhost:8501`).

---

## 🧪 Automated Testing

LinguaFlow AI includes **27 automated tests** covering validation boundaries, HTTP mock responses, error states, and history persistence.

Run the test suite:

```powershell
pytest tests -v
```

**Verified Test Results (27 passed in 0.77s):**
```text
tests/test_history.py::TestHistoryManager::test_initial_history_is_empty PASSED         [  3%]
tests/test_history.py::TestHistoryManager::test_add_entry_saves_correctly PASSED        [  7%]
tests/test_history.py::TestHistoryManager::test_newest_entry_is_first PASSED        [ 11%]
tests/test_history.py::TestHistoryManager::test_max_entries_cap PASSED                  [ 14%]
tests/test_history.py::TestHistoryManager::test_delete_individual_entry PASSED        [ 18%]
tests/test_history.py::TestHistoryManager::test_clear_all_history PASSED                [ 22%]
tests/test_translation.py::TestMockProvider::test_mock_provider_identifies_as_mock PASSED [ 25%]
tests/test_translation.py::TestMockProvider::test_mock_translation_known_phrase PASSED [ 29%]
tests/test_translation.py::TestMockProvider::test_mock_translation_fallback_phrase PASSED [ 33%]
tests/test_translation.py::TestMyMemoryProvider::test_mymemory_successful_translation PASSED [ 37%]
tests/test_translation.py::TestMyMemoryProvider::test_mymemory_rate_limit_handling PASSED [ 40%]
tests/test_translation.py::TestMyMemoryProvider::test_mymemory_timeout_handling PASSED [ 44%]
tests/test_translation.py::TestGoogleCloudProvider::test_missing_api_key_raises_auth_error PASSED [ 48%]
tests/test_translation.py::TestGoogleCloudProvider::test_google_successful_translation PASSED [ 51%]
tests/test_translation.py::TestTranslationServiceOrchestrator::test_translate_and_record_integration PASSED [ 55%]
tests/test_translation.py::TestTranslationServiceOrchestrator::test_empty_input_rejected_before_api_call PASSED [ 59%]
tests/test_validators.py::TestInputValidator::test_validate_valid_text PASSED         [ 62%]
tests/test_validators.py::TestInputValidator::test_validate_empty_text_raises_error PASSED [ 66%]
tests/test_validators.py::TestInputValidator::test_validate_none_or_non_string_raises_error PASSED [ 70%]
tests/test_validators.py::TestInputValidator::test_validate_text_exceeding_max_length PASSED [ 74%]
tests/test_validators.py::TestInputValidator::test_validate_valid_language_pair PASSED [ 77%]
tests/test_validators.py::TestInputValidator::test_validate_auto_source_language PASSED [ 81%]
tests/test_validators.py::TestInputValidator::test_validate_identical_languages_raises_error PASSED [ 85%]
tests/test_validators.py::TestInputValidator::test_validate_unsupported_language_code PASSED [ 88%]
tests/test_validators.py::TestLanguageService::test_supported_languages_contains_required_languages PASSED [ 92%]
tests/test_validators.py::TestLanguageService::test_source_options_includes_auto PASSED [ 96%]
tests/test_validators.py::TestLanguageService::test_target_options_excludes_auto PASSED [100%]

============================= 27 passed in 0.77s =============================
```

---

## 🎓 Technical Interview Q&A

### Q1: What design pattern is used to support multiple translation APIs?
**Answer:** The **Strategy / Provider Pattern**. `BaseTranslationProvider` defines the abstract interface (`translate()`), while `GoogleCloudTranslationProvider`, `MyMemoryTranslationProvider`, and `MockTranslationProvider` implement concrete strategies. The `TranslationService` orchestrator accepts any `BaseTranslationProvider` without coupling business or UI logic to specific vendor SDKs.

### Q2: Why is the Mock provider essential in a production codebase?
**Answer:**
1. **CI/CD Reliability:** Automated pipelines must not fail due to external API downtime or rate-limiting.
2. **Cost & Quota Protection:** Running hundreds of unit tests against commercial APIs rapidly drains billing credits and quota.
3. **Deterministic Verification:** Mock providers return guaranteed outputs, allowing unit tests to verify downstream string handling and history serialization deterministically.

### Q3: How does the application safeguard API keys?
**Answer:** Adhering to Twelve-Factor App methodology:
- API credentials are read from `.env` via `python-dotenv` into OS environment variables.
- `.env` is strictly ignored by `.gitignore` to prevent credential exposure in version control.
- An `.env.example` file is provided with sanitized template placeholders.

---

## 🔮 Future Improvements

1. **Document File Translation:** Add support for uploading and translating `.pdf`, `.docx`, and `.txt` files directly.
2. **Voice & Speech Synthesis:** Integrate Web Speech API or gTTS (Google Text-to-Speech) for audio pronunciation of translations.
3. **Local Neural Translation:** Support local ONNX-quantized models (e.g. MarianMT / OPUS-MT) for 100% private, on-device translation.
4. **Glossary Customization:** Support custom terminology maps for specialized domains (legal, medical, engineering).

---

## 👤 Author & Acknowledgments

- **Intern:** Mohamed Nor
- **Program:** CodeAlpha Artificial Intelligence Internship
- **Project Track:** Language Translation Tool
- **Submission Date:** December 2026
