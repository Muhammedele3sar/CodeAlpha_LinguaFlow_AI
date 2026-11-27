# 📖 LinguaFlow AI: Deep Technical & Architectural Documentation

This documentation provides a deep technical review of the networking, API communication protocols, error management, and software design principles powering **LinguaFlow AI**.

---

## 1. What Are Translation APIs?

A **Translation API** is a network-accessible service that accepts text in a source natural language and applies Machine Translation (MT) models (such as Transformer-based Neural Machine Translation, NMT) to return equivalent semantic text in a target language.

Modern translation APIs:
- Ingest UTF-8 text via HTTP requests (RESTful POST or GET).
- Apply statistical tokenization, sub-word BPE (Byte-Pair Encoding), and attention-based cross-attention decoding across high-dimensional semantic spaces.
- Deliver formatted JSON payloads containing translations, confidence metrics, and detected source languages.

---

## 2. HTTP Methods, Status Codes, and Protocols

### 2.1 HTTP Methods Used
- **`GET` (MyMemory API):**
  - Query parameters are passed in the URL string: `?q=Hello&langpair=en|ar`.
  - Suitable for lightweight queries, but limited by URL character length constraints (typically 2,048 characters max).
- **`POST` (Google Cloud Translation API v2):**
  - Payload parameters are transmitted in the HTTP request body (`Content-Type: application/json` or `application/x-www-form-urlencoded`).
  - Capable of transmitting multi-megabyte payloads without URL length truncation.

### 2.2 Standard HTTP Status Codes Handled in LinguaFlow AI
| Status Code | Meaning | LinguaFlow AI Handling |
|---|---|---|
| **`200 OK`** | Request succeeded | Parses JSON response and creates `TranslationResult`. |
| **`400 Bad Request`** | Malformed parameters | Catches exception, raises descriptive `ValidationError`. |
| **`401 Unauthorized`** | Missing or invalid API key | Raises `AuthenticationError` prompting user for valid credentials. |
| **`403 Forbidden`** | Quota depleted or IP blocked | Raises `AuthenticationError` / `RateLimitExceededError`. |
| **`429 Too Many Requests`** | Rate limit exceeded | Triggers `RateLimitExceededError` advising user to back off or switch providers. |
| **`500 / 503 Server Error`** | Upstream provider outage | Raises `TranslationAPIError` with fallback suggestions. |

---

## 3. JSON Serialization and Data Flow

1. **Client Request:** Text input is validated, stripped of trailing control characters, and serialized into JSON or URL-encoded form:
   ```json
   {
     "q": "Hello world",
     "source": "en",
     "target": "ar",
     "format": "text"
   }
   ```
2. **Transport:** Transmitted over TLS 1.3 (`https://`) using the Python `requests` library with connection pooling and DNS resolution caching.
3. **Server Response:** The provider returns an RFC 8259-compliant JSON string:
   ```json
   {
     "responseData": {
       "translatedText": "مرحبا بالعالم",
       "match": 1.0
     },
     "responseStatus": 200,
     "matches": [
       { "source": "en-US", "translation": "مرحبا بالعالم" }
     ]
   }
   ```
4. **Client Deserialization:** `response.json()` deserializes the byte stream into Python native dictionaries and dataclasses (`TranslationResult`).

---

## 4. Software Design Patterns

### 4.1 The Strategy / Provider Pattern
```python
class BaseTranslationProvider(ABC):
    @abstractmethod
    def translate(self, text: str, target_lang: str, source_lang: str) -> TranslationResult:
        pass
```
- **Separation of Concerns:** `Streamlit` code never interacts with `requests` or API endpoints directly.
- **Interchangeability:** Swapping from `MyMemory` to `Google Cloud` or `Mock` requires zero alterations to the validation, UI, or history management layers.
- **Open-Closed Principle:** New providers (e.g., DeepL, Azure Translator) can be added simply by implementing a new subclass of `BaseTranslationProvider`.

### 4.2 Twelve-Factor App Security
- **No Hardcoded Secrets:** Credentials are never written into source files.
- **Environment Isolation:** Local secrets live in `.env` (ignored by Git); CI/CD pipelines supply secrets through secure runner environment variables.

---

## 5. Persistent History Engine

The `HistoryManager` class provides a thread-safe, resilient JSON storage system:
- **FIFO Ring Buffer:** Newest entries are placed at index `0`. When history exceeds `MAX_HISTORY_ENTRIES` (default: 100), the oldest records are automatically pruned.
- **Atomic File Operations:** Protects against file corruption during concurrent read/write actions by ensuring directory existence before writing.
- **Metadata Tagging:** Each entry records a unique 10-character hexadecimal ID, timestamp (`YYYY-MM-DD HH:MM:SS`), character length, and provider identity (`Live API` vs `Mock`).
