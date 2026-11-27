"""LinguaFlow AI Configuration & Settings Module."""

import os
from pathlib import Path
from typing import Dict
from dotenv import load_dotenv

# Base Paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
CONFIG_DIR: Path = BASE_DIR / "config"
SERVICES_DIR: Path = BASE_DIR / "services"
UTILS_DIR: Path = BASE_DIR / "utils"
ASSETS_DIR: Path = BASE_DIR / "assets"
DATA_DIR: Path = BASE_DIR / "data"
TESTS_DIR: Path = BASE_DIR / "tests"
DOCS_DIR: Path = BASE_DIR / "docs"

# Load environment variables from .env file
ENV_FILE: Path = BASE_DIR / ".env"
if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE)
else:
    load_dotenv()

# Translation Providers
PROVIDER_GOOGLE: str = "google"
PROVIDER_MYMEMORY: str = "mymemory"
PROVIDER_MOCK: str = "mock"

DEFAULT_PROVIDER: str = os.getenv("TRANSLATION_PROVIDER", PROVIDER_MYMEMORY).lower().strip()
GOOGLE_API_KEY: str = os.getenv("GOOGLE_TRANSLATE_API_KEY", "").strip()
MYMEMORY_EMAIL: str = os.getenv("MYMEMORY_EMAIL", "").strip()

# Limits & Timeouts
MAX_INPUT_LENGTH: int = int(os.getenv("MAX_INPUT_LENGTH", "5000"))
API_TIMEOUT_SECONDS: int = int(os.getenv("API_TIMEOUT_SECONDS", "10"))
HISTORY_FILE_PATH: Path = DATA_DIR / "history.json"
MAX_HISTORY_ENTRIES: int = 100

# Verified Supported Languages (ISO 639-1)
SUPPORTED_LANGUAGES: Dict[str, str] = {
    "ar": "Arabic (العربية)",
    "zh": "Chinese (中文)",
    "en": "English",
    "fr": "French (Français)",
    "de": "German (Deutsch)",
    "it": "Italian (Italiano)",
    "ja": "Japanese (日本語)",
    "ms": "Malay (Bahasa Melayu)",
    "pt": "Portuguese (Português)",
    "ru": "Russian (Русский)",
    "es": "Spanish (Español)",
    "tr": "Turkish (Türkçe)",
}

# Auto-detect language token
AUTO_DETECT_CODE: str = "auto"
AUTO_DETECT_LABEL: str = "✨ Auto Detect"
