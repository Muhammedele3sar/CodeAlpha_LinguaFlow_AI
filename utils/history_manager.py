"""Persistent Translation History Manager."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from config.settings import HISTORY_FILE_PATH, MAX_HISTORY_ENTRIES


class HistoryManager:
    """Manages reading, writing, filtering, and purging translation history records."""

    def __init__(self, storage_path: Optional[Path] = None, max_entries: int = MAX_HISTORY_ENTRIES) -> None:
        """Initialize history manager.

        Args:
            storage_path: Path to JSON history storage file.
            max_entries: Maximum number of entries to retain.
        """
        self.storage_path = storage_path or HISTORY_FILE_PATH
        self.max_entries = max_entries
        self._ensure_storage_exists()

    def _ensure_storage_exists(self) -> None:
        """Ensure parent directories and JSON storage file exist."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_path.exists():
            try:
                with open(self.storage_path, "w", encoding="utf-8") as f:
                    json.dump([], f)
            except OSError:
                pass

    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all history records, newest first.

        Returns:
            List of translation history dictionary items.
        """
        if not self.storage_path.exists():
            return []

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except (json.JSONDecodeError, OSError):
            return []

    def add_entry(
        self,
        source_text: str,
        translated_text: str,
        source_lang: str,
        target_lang: str,
        detected_lang: Optional[str] = None,
        provider: str = "api",
        is_mock: bool = False,
    ) -> Dict[str, Any]:
        """Record a completed translation entry.

        Returns:
            The created record dict.
        """
        record = {
            "id": uuid.uuid4().hex[:10],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_text": source_text,
            "translated_text": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "detected_lang": detected_lang or source_lang,
            "provider": provider,
            "is_mock": is_mock,
            "char_count": len(source_text),
        }

        history = self.get_all()
        # Insert at the beginning (newest first)
        history.insert(0, record)

        # Cap at max_entries
        if len(history) > self.max_entries:
            history = history[:self.max_entries]

        self._save(history)
        return record

    def delete_entry(self, entry_id: str) -> bool:
        """Delete an individual history record by ID.

        Args:
            entry_id: Unique record ID.

        Returns:
            True if deleted, False if not found.
        """
        history = self.get_all()
        initial_len = len(history)
        history = [entry for entry in history if entry.get("id") != entry_id]

        if len(history) < initial_len:
            self._save(history)
            return True
        return False

    def clear_all(self) -> None:
        """Purge all history entries."""
        self._save([])

    def _save(self, records: List[Dict[str, Any]]) -> None:
        """Write records to JSON storage safely."""
        try:
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
        except OSError:
            pass
