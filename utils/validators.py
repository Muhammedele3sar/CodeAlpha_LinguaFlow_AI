"""Input and Parameter Validation Utilities."""

from typing import Tuple
from config.settings import MAX_INPUT_LENGTH, SUPPORTED_LANGUAGES, AUTO_DETECT_CODE


class ValidationError(Exception):
    """Custom exception raised when translation input fails validation checks."""
    pass


class InputValidator:
    """Validates user text inputs and language parameter pairings."""

    @staticmethod
    def validate_text(text: str, max_length: int = MAX_INPUT_LENGTH) -> str:
        """Validate input string content and length.

        Args:
            text: Raw input string.
            max_length: Maximum allowed character count.

        Returns:
            Sanitized, stripped input text.

        Raises:
            ValidationError: If text is empty, whitespace-only, or exceeds max_length.
        """
        if text is None:
            raise ValidationError("Input text cannot be None.")

        if not isinstance(text, str):
            raise ValidationError("Input must be a valid text string.")

        cleaned = text.strip()
        if not cleaned:
            raise ValidationError("Please enter text to translate. Empty input cannot be processed.")

        if len(cleaned) > max_length:
            raise ValidationError(
                f"Input exceeds maximum allowed length of {max_length} characters (current: {len(cleaned)})."
            )

        return cleaned

    @staticmethod
    def validate_language_pair(source_lang: str, target_lang: str) -> Tuple[str, str]:
        """Validate source and target language compatibility.

        Args:
            source_lang: Source ISO code or 'auto'.
            target_lang: Target ISO code.

        Returns:
            Tuple of validated (source_lang, target_lang) in lowercase.

        Raises:
            ValidationError: If either code is invalid or identical.
        """
        if not source_lang or not isinstance(source_lang, str):
            raise ValidationError("Source language code is missing or invalid.")

        if not target_lang or not isinstance(target_lang, str):
            raise ValidationError("Target language code is missing or invalid.")

        src = source_lang.lower().strip()
        tgt = target_lang.lower().strip()

        is_valid_source = (src == AUTO_DETECT_CODE or src in SUPPORTED_LANGUAGES)
        is_valid_target = (tgt in SUPPORTED_LANGUAGES)

        if not is_valid_source:
            raise ValidationError(f"Unsupported source language code: '{src}'.")

        if not is_valid_target:
            raise ValidationError(f"Unsupported target language code: '{tgt}'.")

        if src != AUTO_DETECT_CODE and src == tgt:
            raise ValidationError("Source and target languages cannot be identical.")

        return src, tgt
