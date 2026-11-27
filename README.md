# 🌐 LinguaFlow AI
### Enterprise-Style Multi-Provider Language Translation Application

![Python](https://img.shields.io/badge/Python-3.13-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B.svg)
![Requests](https://img.shields.io/badge/Requests-2.34.2-2CA5E0.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**LinguaFlow AI** is a multi-language translation application developed as part of the **CodeAlpha Artificial Intelligence Internship** (November 10 – December 10, 2026).

The application provides text translation across 12 languages, automatic source-language detection, translation history, and a modular provider architecture that integrates multiple translation services.

It supports Google Cloud Translation API (v2), MyMemory Translation API, and an offline Mock Provider for development and testing.

---

## 📑 Table of Contents

- [Project Overview](#-project-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Supported Languages](#-supported-languages)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [API Configuration](#-api-configuration)
- [Installation](#-installation)
- [Running the Application](#-running-the-application)
- [Automated Testing](#-automated-testing)
- [Technical Architecture](#-technical-architecture)
- [Technical Interview Q&A](#-technical-interview-qa)
- [Future Improvements](#-future-improvements)
- [Author](#-author)

---

## 🌟 Project Overview

Modern applications often need reliable translation services to support communication across different languages.

LinguaFlow AI addresses this requirement through a modular Python application designed around three main engineering principles:

1. **Provider Flexibility:** Switch between different translation services without coupling the application interface to a specific API.
2. **Input Validation:** Validate text, language codes, and translation settings before processing requests.
3. **Persistent History:** Maintain translation records using JSON-based local storage.

The application separates its user interface, business logic, API providers, validation utilities, and history management into independent modules.

---

## ✨ Key Features

### Multi-Provider Translation

- **MyMemory Translation API:** Public translation service that can be used without a Google API key.
- **Google Cloud Translation API (v2):** Integration with Google's translation service using API key authentication.
- **Mock Provider:** Offline simulated provider for development and automated testing.

### Language Detection and Selection

- Automatic source-language detection through the selected translation provider.
- Support for 12 major languages.
- Language selection using ISO 639-1 codes.
- Source and target language swapping.

### Interactive User Interface

- Streamlit-based web dashboard.
- Custom responsive styling.
- Real-time character counter.
- Configurable input length validation.
- Quick-copy translation output.
- Sample translation shortcuts.
- Provider selection through the application interface.

### Translation History

- JSON-based persistent history.
- Timestamped translation records.
- Character-count and provider information.
- Individual history entry deletion.
- Clear-all history functionality.

---

## 🏛️ System Architecture

LinguaFlow AI follows a modular, provider-based architecture.

```text
                 User Interaction
                  Streamlit UI
                       |
                       v
              Input Validation
                       |
                       v
              Translation Service
                       |
                       v
           Base Translation Provider
                       |
          +------------+------------+
          |            |            |
          v            v            v
      MyMemory       Google        Mock
      Provider       Provider     Provider
          |            |            |
          +------------+------------+
                       |
                       v
             Translation Result
                       |
                       v
               History Manager
                       |
                       v
                 JSON Storage
```

### Main Components

| Component | Responsibility |
|---|---|
| Streamlit UI | User interaction and application interface |
| InputValidator | Text and language-pair validation |
| TranslationService | Coordinates translation operations |
| BaseTranslationProvider | Defines the provider interface |
| MyMemoryProvider | Handles MyMemory API requests |
| GoogleCloudProvider | Handles Google Cloud Translation requests |
| MockProvider | Provides simulated offline translations |
| HistoryManager | Stores and manages translation history |

---

## 🌍 Supported Languages

The application supports the following 12 languages:

| Code | Language | Native Name |
|---|---|---|
| `ar` | Arabic | العربية |
| `zh` | Chinese | 中文 |
| `en` | English | English |
| `fr` | French | Français |
| `de` | German | Deutsch |
| `it` | Italian | Italiano |
| `ja` | Japanese | 日本語 |
| `ms` | Malay | Bahasa Melayu |
| `pt` | Portuguese | Português |
| `ru` | Russian | Русский |
| `es` | Spanish | Español |
| `tr` | Turkish | Türkçe |

Language availability and automatic detection behavior may depend on the selected translation provider.

---

## 🛠️ Technology Stack

| Layer | Technology | Version |
|---|---|---|
| Programming Language | Python | 3.13 |
| Web Interface | Streamlit | 1.67.0 |
| HTTP Client | Requests | 2.34.2 |
| Environment Configuration | python-dotenv | 1.2.4 |
| Data Persistence | JSON | Native |
| Automated Testing | Pytest | 9.2.0 |
| External Translation | Google Cloud Translation API | v2 |
| External Translation | MyMemory REST API | — |

---

## 📁 Project Structure

```text
LinguaFlow_AI/
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── services/
│   ├── __init__.py
│   ├── api_provider.py
│   ├── language_service.py
│   └── translation_service.py
│
├── utils/
│   ├── __init__.py
│   ├── validators.py
│   └── history_manager.py
│
├── assets/
│   └── styles.css
│
├── data/
│   └── history.json
│
├── tests/
│   ├── test_validators.py
│   ├── test_history.py
│   └── test_translation.py
│
├── docs/
│   └── TECHNICAL_DOCUMENTATION.md
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

**Note:** The `.env` file contains local credentials and should not be committed to GitHub. Create it locally using `.env.example` as a template. The history JSON file is used for local translation-history persistence.

---

## 🔑 API Configuration

LinguaFlow AI supports three provider options.

### Option 1: MyMemory API

The application can use the MyMemory translation service without requiring a Google API key.

Optional email configuration may be supported through the `MYMEMORY_EMAIL` environment variable.

MyMemory usage is subject to the provider's current rate limits and service policies.

### Option 2: Google Cloud Translation API (v2)

To configure Google Cloud Translation:

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a Google Cloud project.
3. Enable the Cloud Translation API.
4. Create an API key under **APIs & Services → Credentials**.
5. Add the key to your local `.env` file.

Example:

```env
TRANSLATION_PROVIDER=google
GOOGLE_TRANSLATE_API_KEY=your_google_api_key
```

Keep your API key private. Never upload your actual `.env` file or expose credentials in source code.

If using the application's runtime API-key input, configure it according to the application's available UI options.

### Option 3: Mock Provider

The Mock Provider enables offline development and testing without relying on external translation services.

Example:

```env
TRANSLATION_PROVIDER=mock
```

Its output is simulated and should not be treated as a real machine translation service.

---

## 🚀 Installation

### Prerequisites

- Python 3.13 or a compatible Python version.
- pip package manager.
- Git (optional, for cloning the repository).

### 1. Clone the Repository

```bash
git clone https://github.com/Muhammedele3sar/CodeAlpha_LinguaFlow_AI.git
```

### 2. Navigate to the Project

```bash
cd CodeAlpha_LinguaFlow_AI
```

### 3. Create a Virtual Environment

**Windows:**

```powershell
python -m venv venv
```

**Linux / macOS:**

```bash
python3 -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Add the required provider configuration if you intend to use Google Cloud Translation.

---

## 💻 Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

After startup, open the local address displayed in your terminal.

The default Streamlit address is:

```text
http://localhost:8501
```

---

## 🧪 Automated Testing

The project includes automated tests covering:

- Input validation.
- Language-code validation.
- Translation provider behavior.
- Mock translation functionality.
- MyMemory API response handling.
- Google Cloud API response handling.
- Error and timeout scenarios.
- Translation history operations.
- Translation service orchestration.

### Run Tests

```bash
pytest tests -v
```

### Recorded Test Results

The project's documented test run reports:

```text
27 passed in 0.77s
```

The test suite uses mocked API responses where appropriate, allowing provider behavior and error handling to be tested without depending on live external API requests.

---

## ⚙️ Technical Architecture

### 1. Provider Pattern

The application uses a common provider interface to support multiple translation backends.

Each provider implements the translation operation while the main translation service interacts with the common interface.

This reduces dependency on individual API implementations and makes it easier to add new providers.

### 2. Translation Service

The `TranslationService` coordinates the translation workflow.

Its responsibilities include:

- Receiving translation requests.
- Validating input through the validation layer.
- Calling the selected provider.
- Processing the translation result.
- Recording successful translations in history.

### 3. Input Validation

The validation layer handles:

- Empty input.
- Invalid input types.
- Maximum text length.
- Unsupported language codes.
- Invalid source and target language combinations.
- Automatic source-language selection.

### 4. History Management

The `HistoryManager` handles local translation-history persistence using JSON.

It supports adding, retrieving, deleting, and clearing translation records.

### 5. Error Handling

The provider layer handles external API communication and relevant failure scenarios, including unsuccessful responses, timeouts, and rate-limit errors.

This helps prevent external service failures from unnecessarily disrupting the application.

---

## 🎓 Technical Interview Q&A

### Q1: How does the application support multiple translation APIs?

**Answer:**

It uses a Provider Pattern with a common base interface. Each provider implements the same translation operation, allowing the main translation service to work with different backends without depending on their internal implementation.

### Q2: Why use a Mock Provider?

**Answer:**

A Mock Provider is useful for:

- Testing without external network requests.
- Avoiding unnecessary API usage.
- Simulating predictable responses.
- Testing error-handling and application workflows.
- Supporting offline development.

### Q3: Why use Streamlit?

**Answer:**

Streamlit provides a practical way to build interactive Python web applications. It allows the application to expose its translation functionality through a user-friendly interface without requiring a separate frontend framework.

### Q4: How are API credentials managed?

**Answer:**

The application uses environment-based configuration with `python-dotenv`. Sensitive credentials are stored in a local `.env` file, while `.env.example` provides a template without exposing actual secrets.

The `.gitignore` file should exclude the real `.env` file from version control.

### Q5: Why store history in JSON?

**Answer:**

JSON provides a lightweight persistence solution for a small standalone application. It is easy to read, serialize, and manage without requiring an external database.

---

## 🔮 Future Improvements

Potential future enhancements include:

1. **Document Translation:** Support PDF, DOCX, and TXT file translation.
2. **Voice Translation:** Add speech recognition and text-to-speech functionality.
3. **Local Translation Models:** Integrate local neural translation models such as MarianMT or OPUS-MT.
4. **Custom Glossaries:** Allow users to define domain-specific terminology.
5. **Database Integration:** Replace JSON storage with a database for larger deployments.
6. **User Accounts:** Introduce authentication and personalized translation history.

---

## 👤 Author & Acknowledgments

**Mohamed Nor**

- **Program:** CodeAlpha Artificial Intelligence Internship
- **Project:** Language Translation Tool
- **Track:** Artificial Intelligence
- **Submission Period:** November 10 – December 10, 2026

Developed as part of the CodeAlpha AI Internship, demonstrating practical Python development, API integration, modular software architecture, and automated testing.

---

## 📄 License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for details, if included in the repository.

---

**Built with Python and Streamlit.**