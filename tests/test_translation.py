"""Unit and integration tests for Translation API Providers & TranslationService."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
import requests

from services.api_provider import (
    AuthenticationError,
    GoogleCloudTranslationProvider,
    MockTranslationProvider,
    MyMemoryTranslationProvider,
    RateLimitExceededError,
    TranslationAPIError,
    TranslationResult,
)
from services.translation_service import TranslationService
from utils.history_manager import HistoryManager
from utils.validators import ValidationError


class TestMockProvider:
    """Test suite for offline simulated translation provider."""

    def test_mock_provider_identifies_as_mock(self):
        provider = MockTranslationProvider()
        assert provider.is_mock is True
        assert "Mock" in provider.name

    def test_mock_translation_known_phrase(self):
        provider = MockTranslationProvider()
        res = provider.translate("Hello", target_lang="ar", source_lang="en")
        assert isinstance(res, TranslationResult)
        assert res.translated_text == "مرحباً"
        assert res.is_mock is True

    def test_mock_translation_fallback_phrase(self):
        provider = MockTranslationProvider()
        res = provider.translate("Supercalifragilistic", target_lang="de", source_lang="en")
        assert "[MOCK -> DE]:" in res.translated_text
        assert res.is_mock is True


class TestMyMemoryProvider:
    """Test suite for MyMemory API provider with mocked HTTP network calls."""

    @patch("services.api_provider.requests.get")
    def test_mymemory_successful_translation(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "responseData": {"translatedText": "Bonjour"},
            "responseStatus": 200,
            "matches": [{"source": "en-US", "translation": "Bonjour"}],
        }
        mock_get.return_value = mock_response

        provider = MyMemoryTranslationProvider()
        res = provider.translate("Hello", target_lang="fr", source_lang="en")

        assert res.translated_text == "Bonjour"
        assert res.is_mock is False
        assert res.target_language == "fr"
        assert res.detected_language == "en"

    @patch("services.api_provider.requests.get")
    def test_mymemory_rate_limit_handling(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response

        provider = MyMemoryTranslationProvider()
        with pytest.raises(RateLimitExceededError):
            provider.translate("Hello", target_lang="es")

    @patch("services.api_provider.requests.get")
    def test_mymemory_timeout_handling(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

        provider = MyMemoryTranslationProvider()
        with pytest.raises(TranslationAPIError, match="timed out"):
            provider.translate("Hello", target_lang="it")


class TestGoogleCloudProvider:
    """Test suite for Google Cloud Translation v2 API provider."""

    def test_missing_api_key_raises_auth_error(self):
        provider = GoogleCloudTranslationProvider(api_key="")
        with pytest.raises(AuthenticationError, match="API key is missing"):
            provider.translate("Hello", target_lang="es")

    @patch("services.api_provider.requests.post")
    def test_google_successful_translation(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {
                "translations": [
                    {
                        "translatedText": "Hola",
                        "detectedSourceLanguage": "en",
                    }
                ]
            }
        }
        mock_post.return_value = mock_response

        provider = GoogleCloudTranslationProvider(api_key="AIzaSy_fake_test_key")
        res = provider.translate("Hello", target_lang="es", source_lang="auto")

        assert res.translated_text == "Hola"
        assert res.detected_language == "en"
        assert res.provider_name == "Google Cloud Translation API"


class TestTranslationServiceOrchestrator:
    """Test suite for TranslationService integrating validation and history recording."""

    def test_translate_and_record_integration(self, tmp_path: Path):
        history_file = tmp_path / "orchestrator_history.json"
        hist_mgr = HistoryManager(storage_path=history_file)
        mock_prov = MockTranslationProvider()

        service = TranslationService(provider=mock_prov, history_manager=hist_mgr)
        result = service.translate_and_record(
            text="Thank you",
            target_lang="ar",
            source_lang="en",
            save_history=True,
        )

        assert result.translated_text == "شكراً لك"
        records = hist_mgr.get_all()
        assert len(records) == 1
        assert records[0]["source_text"] == "Thank you"
        assert records[0]["translated_text"] == "شكراً لك"

    def test_empty_input_rejected_before_api_call(self):
        service = TranslationService(provider=MockTranslationProvider())
        with pytest.raises(ValidationError):
            service.translate_and_record("", target_lang="fr")
