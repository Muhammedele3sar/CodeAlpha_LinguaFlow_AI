"""Language Catalog & Language Code Service."""

from typing import Dict, List, Optional
from config.settings import SUPPORTED_LANGUAGES, AUTO_DETECT_CODE, AUTO_DETECT_LABEL


class LanguageService:
    """Provides ISO 639-1 language code validation, lookup, and list formatting."""

    @staticmethod
    def get_supported_languages() -> Dict[str, str]:
        """Return dictionary mapping ISO language code to human-readable name."""
        return SUPPORTED_LANGUAGES.copy()

    @staticmethod
    def get_source_language_options() -> Dict[str, str]:
        """Return language mapping for source selection including Auto-Detect."""
        options = {AUTO_DETECT_CODE: AUTO_DETECT_LABEL}
        options.update(SUPPORTED_LANGUAGES)
        return options

    @staticmethod
    def get_target_language_options() -> Dict[str, str]:
        """Return language mapping for target selection (excludes Auto-Detect)."""
        return SUPPORTED_LANGUAGES.copy()

    @staticmethod
    def is_valid_source_code(code: str) -> bool:
        """Verify if a code is valid for source selection (including auto)."""
        if not code or not isinstance(code, str):
            return False
        code = code.lower().strip()
        return code == AUTO_DETECT_CODE or code in SUPPORTED_LANGUAGES

    @staticmethod
    def is_valid_target_code(code: str) -> bool:
        """Verify if a code is valid for target selection (strict ISO match)."""
        if not code or not isinstance(code, str):
            return False
        code = code.lower().strip()
        return code in SUPPORTED_LANGUAGES

    @staticmethod
    def get_language_name(code: str) -> str:
        """Look up readable name for a code, with graceful fallback."""
        if not code:
            return "Unknown"
        code = code.lower().strip()
        if code == AUTO_DETECT_CODE:
            return AUTO_DETECT_LABEL
        return SUPPORTED_LANGUAGES.get(code, code.upper())
