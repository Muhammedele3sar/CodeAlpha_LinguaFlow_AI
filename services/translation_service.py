"""High-level Translation Service Orchestrator."""

from typing import Optional
from config.settings import (
    DEFAULT_PROVIDER,
    GOOGLE_API_KEY,
    MYMEMORY_EMAIL,
    PROVIDER_GOOGLE,
    PROVIDER_MOCK,
    PROVIDER_MYMEMORY,
)
from services.api_provider import (
    BaseTranslationProvider,
    GoogleCloudTranslationProvider,
    MockTranslationProvider,
    MyMemoryTranslationProvider,
    RateLimitExceededError,
    TranslationAPIError,
    TranslationResult,
)
from utils.history_manager import HistoryManager
from utils.validators import InputValidator, ValidationError


class TranslationService:
    """Coordinates input validation, API provider routing, translation execution, and history persistence."""

    def __init__(
        self,
        provider: Optional[BaseTranslationProvider] = None,
        history_manager: Optional[HistoryManager] = None,
    ) -> None:
        """Initialize the translation service.

        Args:
            provider: Custom BaseTranslationProvider (or auto-selected based on config).
            history_manager: Optional custom HistoryManager.
        """
        self.provider = provider or self._resolve_default_provider()
        self.history_manager = history_manager or HistoryManager()

    def _resolve_default_provider(self) -> BaseTranslationProvider:
        """Instantiate the active translation provider based on configuration."""
        provider_type = DEFAULT_PROVIDER

        if provider_type == PROVIDER_GOOGLE:
            return GoogleCloudTranslationProvider(api_key=GOOGLE_API_KEY)
        elif provider_type == PROVIDER_MOCK:
            return MockTranslationProvider()
        else:
            # Default to MyMemory
            return MyMemoryTranslationProvider(email=MYMEMORY_EMAIL)

    def set_provider(self, provider: BaseTranslationProvider) -> None:
        """Switch the active translation provider at runtime."""
        self.provider = provider

    def set_provider_by_name(self, provider_name: str, api_key: Optional[str] = None) -> None:
        """Switch active provider by string identifier."""
        name = provider_name.lower().strip()
        if name == PROVIDER_GOOGLE:
            self.provider = GoogleCloudTranslationProvider(api_key=api_key or GOOGLE_API_KEY)
        elif name == PROVIDER_MOCK:
            self.provider = MockTranslationProvider()
        else:
            self.provider = MyMemoryTranslationProvider(email=MYMEMORY_EMAIL)

    def translate_and_record(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
        save_history: bool = True,
    ) -> TranslationResult:
        """Validate input, execute translation, and save to translation history.

        Args:
            text: Text to translate.
            target_lang: Target ISO language code.
            source_lang: Source ISO code or 'auto'.
            save_history: Whether to append to history storage.

        Returns:
            TranslationResult object.

        Raises:
            ValidationError: On bad text or invalid language pairings.
            TranslationAPIError: On API communication failures.
        """
        # Step 1: Input Validation
        cleaned_text = InputValidator.validate_text(text)
        src, tgt = InputValidator.validate_language_pair(source_lang, target_lang)

        # Step 2: Translation Execution
        result = self.provider.translate(
            text=cleaned_text,
            target_lang=tgt,
            source_lang=src,
        )

        # Step 3: Record in persistent history
        if save_history:
            self.history_manager.add_entry(
                source_text=result.source_text,
                translated_text=result.translated_text,
                source_lang=result.source_language,
                target_lang=result.target_language,
                detected_lang=result.detected_language,
                provider=result.provider_name,
                is_mock=result.is_mock,
            )

        return result
