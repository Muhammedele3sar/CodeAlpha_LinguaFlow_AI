"""Translation API Providers Architecture.

Defines the abstract TranslationProvider base class and concrete implementations:
1. GoogleCloudTranslationProvider (Official Cloud Translation v2 API)
2. MyMemoryTranslationProvider (Free public REST Translation API with auto-detection)
3. MockTranslationProvider (Deterministic offline provider for development and unit testing)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional
import requests

from config.settings import API_TIMEOUT_SECONDS, GOOGLE_API_KEY, MYMEMORY_EMAIL


class TranslationAPIError(Exception):
    """Raised when an external translation API call fails or returns an error status code."""
    pass


class RateLimitExceededError(TranslationAPIError):
    """Raised when translation quota or rate limit has been exceeded."""
    pass


class AuthenticationError(TranslationAPIError):
    """Raised when an API key is missing, invalid, or unauthorized."""
    pass


@dataclass
class TranslationResult:
    """Standardized result returned by any TranslationProvider."""

    source_text: str
    translated_text: str
    source_language: str
    target_language: str
    detected_language: Optional[str]
    provider_name: str
    is_mock: bool = False
    raw_response: Optional[Dict[str, Any]] = None


class BaseTranslationProvider(ABC):
    """Abstract Base Class for translation API providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider identifier."""
        pass

    @property
    @abstractmethod
    def is_mock(self) -> bool:
        """Indicates whether this is a simulated local mock provider."""
        pass

    @abstractmethod
    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        timeout: int = API_TIMEOUT_SECONDS,
    ) -> TranslationResult:
        """Execute translation request through the underlying API provider.

        Args:
            text: Text to translate.
            target_lang: ISO 639-1 target language code.
            source_lang: ISO 639-1 source language code or 'auto'.
            timeout: HTTP request timeout in seconds.

        Returns:
            Standardized TranslationResult.

        Raises:
            TranslationAPIError: On network, HTTP, or serialization failure.
            RateLimitExceededError: When quota is exhausted.
            AuthenticationError: When credentials fail.
        """
        pass


class MyMemoryTranslationProvider(BaseTranslationProvider):
    """Translation provider using MyMemory REST API.
    
    MyMemory is a free public translation memory service supporting automatic
    language detection and standard language pairs without mandatory API keys.
    """

    BASE_URL: str = "https://api.mymemory.translated.net/get"

    def __init__(self, email: Optional[str] = None) -> None:
        self.email = email or MYMEMORY_EMAIL

    @property
    def name(self) -> str:
        return "MyMemory Translation API"

    @property
    def is_mock(self) -> bool:
        return False

    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        timeout: int = API_TIMEOUT_SECONDS,
    ) -> TranslationResult:
        # MyMemory language pair format: 'src|tgt' or 'autodetect|tgt'
        src_param = "autodetect" if source_lang == "auto" else source_lang
        langpair = f"{src_param}|{target_lang}"

        params: Dict[str, Any] = {
            "q": text,
            "langpair": langpair,
        }
        if self.email:
            params["de"] = self.email

        try:
            response = requests.get(
                self.BASE_URL,
                params=params,
                timeout=timeout,
                headers={"User-Agent": "LinguaFlowAI/1.0 (CodeAlpha AI Internship)"},
            )
        except requests.exceptions.Timeout:
            raise TranslationAPIError(f"Request to {self.name} timed out after {timeout} seconds.")
        except requests.exceptions.ConnectionError:
            raise TranslationAPIError(f"Network connection error contacting {self.name}. Check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise TranslationAPIError(f"HTTP request error: {str(e)}")

        if response.status_code == 429:
            raise RateLimitExceededError("MyMemory API rate limit exceeded. Please wait or configure an API key.")
        elif response.status_code != 200:
            raise TranslationAPIError(f"MyMemory API returned unexpected HTTP status {response.status_code}.")

        try:
            data = response.json()
        except ValueError:
            raise TranslationAPIError("Failed to parse JSON response from translation service.")

        status_code = data.get("responseStatus")
        if status_code == 403 or status_code == 429:
            details = data.get("responseDetails", "Rate limit or quota reached.")
            raise RateLimitExceededError(f"MyMemory API limit: {details}")
        elif status_code not in (200, "200", None) and not data.get("responseData"):
            details = data.get("responseDetails", "Translation error.")
            raise TranslationAPIError(f"MyMemory API Error ({status_code}): {details}")

        response_data = data.get("responseData", {})
        translated_text = response_data.get("translatedText", "")

        if not translated_text and data.get("matches"):
            # Fallback to top translation match if responseData is blank
            translated_text = data["matches"][0].get("translation", "")

        if not translated_text:
            translated_text = text  # Graceful fallback if empty

        # Detect language if reported
        detected_lang = None
        matches = data.get("matches", [])
        if matches and isinstance(matches, list):
            detected_lang = matches[0].get("source", None)
            if detected_lang and "-" in detected_lang:
                detected_lang = detected_lang.split("-")[0].lower()

        return TranslationResult(
            source_text=text,
            translated_text=translated_text,
            source_language=source_lang,
            target_language=target_lang,
            detected_language=detected_lang or (source_lang if source_lang != "auto" else None),
            provider_name=self.name,
            is_mock=False,
            raw_response=data,
        )


class GoogleCloudTranslationProvider(BaseTranslationProvider):
    """Translation provider using Google Cloud Translation Basic (v2) API."""

    BASE_URL: str = "https://translation.googleapis.com/language/translate/v2"

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or GOOGLE_API_KEY

    @property
    def name(self) -> str:
        return "Google Cloud Translation API"

    @property
    def is_mock(self) -> bool:
        return False

    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        timeout: int = API_TIMEOUT_SECONDS,
    ) -> TranslationResult:
        if not self.api_key:
            raise AuthenticationError(
                "Google Cloud Translation API key is missing. "
                "Set GOOGLE_TRANSLATE_API_KEY in your .env file or choose another provider."
            )

        params: Dict[str, Any] = {
            "key": self.api_key,
            "q": text,
            "target": target_lang,
            "format": "text",
        }
        if source_lang != "auto":
            params["source"] = source_lang

        try:
            response = requests.post(self.BASE_URL, params=params, timeout=timeout)
        except requests.exceptions.Timeout:
            raise TranslationAPIError(f"Request to Google Cloud Translation timed out after {timeout}s.")
        except requests.exceptions.ConnectionError:
            raise TranslationAPIError("Network connection error reaching Google Cloud Translation.")
        except requests.exceptions.RequestException as e:
            raise TranslationAPIError(f"Google Cloud HTTP error: {str(e)}")

        if response.status_code == 400:
            raise TranslationAPIError(f"Google Translation Bad Request: {response.text}")
        elif response.status_code in (401, 403):
            raise AuthenticationError("Google Translation API authentication failed. Verify your API key.")
        elif response.status_code == 429:
            raise RateLimitExceededError("Google Cloud Translation quota or rate limit exceeded.")
        elif response.status_code != 200:
            raise TranslationAPIError(f"Google Cloud Translation returned HTTP {response.status_code}: {response.text}")

        data = response.json()
        translations = data.get("data", {}).get("translations", [])
        if not translations:
            raise TranslationAPIError("No translation returned by Google Cloud API.")

        item = translations[0]
        translated_text = item.get("translatedText", "")
        detected_lang = item.get("detectedSourceLanguage", None)

        return TranslationResult(
            source_text=text,
            translated_text=translated_text,
            source_language=source_lang,
            target_language=target_lang,
            detected_language=detected_lang or (source_lang if source_lang != "auto" else None),
            provider_name=self.name,
            is_mock=False,
            raw_response=data,
        )


class MockTranslationProvider(BaseTranslationProvider):
    """Deterministic, offline mock provider for local development, fallback, and automated unit testing."""

    # Lexicon of realistic mock translations for common test phrases
    SAMPLE_VOCAB: Dict[str, Dict[str, str]] = {
        "hello": {
            "ar": "مرحباً",
            "fr": "Bonjour",
            "de": "Hallo",
            "es": "Hola",
            "it": "Ciao",
            "zh": "你好",
            "ja": "こんにちは",
            "tr": "Merhaba",
            "ms": "Helo",
            "pt": "Olá",
            "ru": "Привет",
            "en": "Hello",
        },
        "good morning": {
            "ar": "صباح الخير",
            "fr": "Bonjour",
            "de": "Guten Morgen",
            "es": "Buenos días",
            "it": "Buongiorno",
            "zh": "早上好",
            "ja": "おはようございます",
            "tr": "Günaydın",
            "ms": "Selamat pagi",
            "pt": "Bom dia",
            "ru": "Доброе утро",
            "en": "Good morning",
        },
        "thank you": {
            "ar": "شكراً لك",
            "fr": "Merci",
            "de": "Danke",
            "es": "Gracias",
            "it": "Grazie",
            "zh": "谢谢",
            "ja": "ありがとう",
            "tr": "Teşekkür ederim",
            "ms": "Terima kasih",
            "pt": "Obrigado",
            "ru": "Спасибо",
            "en": "Thank you",
        },
    }

    @property
    def name(self) -> str:
        return "Simulated Mock Provider (Local / Offline)"

    @property
    def is_mock(self) -> bool:
        return True

    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        timeout: int = API_TIMEOUT_SECONDS,
    ) -> TranslationResult:
        normalized_key = text.strip().lower()
        
        # Check mock dictionary
        if normalized_key in self.SAMPLE_VOCAB and target_lang in self.SAMPLE_VOCAB[normalized_key]:
            translated_text = self.SAMPLE_VOCAB[normalized_key][target_lang]
        else:
            # Deterministic, clearly-labeled simulated translation
            translated_text = f"[MOCK -> {target_lang.upper()}]: {text}"

        detected = "en" if source_lang == "auto" else source_lang

        return TranslationResult(
            source_text=text,
            translated_text=translated_text,
            source_language=source_lang,
            target_language=target_lang,
            detected_language=detected,
            provider_name=self.name,
            is_mock=True,
            raw_response={"mock": True, "note": "Deterministic simulated translation"},
        )
