"""Unit and integration tests for InputValidator and language pair validation."""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from utils.validators import InputValidator, ValidationError
from services.language_service import LanguageService


class TestInputValidator:
    """Test suite for text and language pairing validation."""

    def test_validate_valid_text(self):
        cleaned = InputValidator.validate_text("  Hello world!  ")
        assert cleaned == "Hello world!"

    def test_validate_empty_text_raises_error(self):
        with pytest.raises(ValidationError, match="Empty input"):
            InputValidator.validate_text("")

        with pytest.raises(ValidationError, match="Empty input"):
            InputValidator.validate_text("     ")

    def test_validate_none_or_non_string_raises_error(self):
        with pytest.raises(ValidationError):
            InputValidator.validate_text(None)  # type: ignore

        with pytest.raises(ValidationError):
            InputValidator.validate_text(12345)  # type: ignore

    def test_validate_text_exceeding_max_length(self):
        long_text = "a" * 105
        with pytest.raises(ValidationError, match="maximum allowed length"):
            InputValidator.validate_text(long_text, max_length=100)

    def test_validate_valid_language_pair(self):
        src, tgt = InputValidator.validate_language_pair("en", "ar")
        assert src == "en"
        assert tgt == "ar"

    def test_validate_auto_source_language(self):
        src, tgt = InputValidator.validate_language_pair("auto", "fr")
        assert src == "auto"
        assert tgt == "fr"

    def test_validate_identical_languages_raises_error(self):
        with pytest.raises(ValidationError, match="cannot be identical"):
            InputValidator.validate_language_pair("en", "en")

    def test_validate_unsupported_language_code(self):
        with pytest.raises(ValidationError, match="Unsupported source"):
            InputValidator.validate_language_pair("xx_invalid", "en")

        with pytest.raises(ValidationError, match="Unsupported target"):
            InputValidator.validate_language_pair("en", "yy_invalid")


class TestLanguageService:
    """Test suite for LanguageService catalog."""

    def test_supported_languages_contains_required_languages(self):
        langs = LanguageService.get_supported_languages()
        required = ["ar", "en", "fr", "de", "es", "it", "zh", "ja", "tr", "ms", "pt", "ru"]
        for code in required:
            assert code in langs

    def test_source_options_includes_auto(self):
        opts = LanguageService.get_source_language_options()
        assert "auto" in opts

    def test_target_options_excludes_auto(self):
        opts = LanguageService.get_target_language_options()
        assert "auto" not in opts
