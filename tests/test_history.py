"""Unit and integration tests for HistoryManager."""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from utils.history_manager import HistoryManager


@pytest.fixture
def temp_history(tmp_path: Path) -> HistoryManager:
    """Fixture providing a HistoryManager instance with isolated temporary storage."""
    temp_file = tmp_path / "test_history.json"
    return HistoryManager(storage_path=temp_file, max_entries=5)


class TestHistoryManager:
    """Test suite for persistent translation history operations."""

    def test_initial_history_is_empty(self, temp_history: HistoryManager):
        assert temp_history.get_all() == []

    def test_add_entry_saves_correctly(self, temp_history: HistoryManager):
        entry = temp_history.add_entry(
            source_text="Hello",
            translated_text="مرحباً",
            source_lang="en",
            target_lang="ar",
            detected_lang="en",
            provider="TestProvider",
            is_mock=False,
        )

        assert entry["source_text"] == "Hello"
        assert entry["translated_text"] == "مرحباً"
        assert "id" in entry
        assert "timestamp" in entry

        history = temp_history.get_all()
        assert len(history) == 1
        assert history[0]["id"] == entry["id"]

    def test_newest_entry_is_first(self, temp_history: HistoryManager):
        temp_history.add_entry("One", "Un", "en", "fr")
        temp_history.add_entry("Two", "Deux", "en", "fr")

        history = temp_history.get_all()
        assert len(history) == 2
        assert history[0]["source_text"] == "Two"
        assert history[1]["source_text"] == "One"

    def test_max_entries_cap(self, temp_history: HistoryManager):
        # max_entries is set to 5 in fixture
        for i in range(10):
            temp_history.add_entry(f"Text {i}", f"Trans {i}", "en", "es")

        history = temp_history.get_all()
        assert len(history) == 5
        assert history[0]["source_text"] == "Text 9"

    def test_delete_individual_entry(self, temp_history: HistoryManager):
        e1 = temp_history.add_entry("First", "Erste", "en", "de")
        e2 = temp_history.add_entry("Second", "Zweite", "en", "de")

        assert len(temp_history.get_all()) == 2
        deleted = temp_history.delete_entry(e1["id"])
        assert deleted is True

        history = temp_history.get_all()
        assert len(history) == 1
        assert history[0]["id"] == e2["id"]

    def test_clear_all_history(self, temp_history: HistoryManager):
        temp_history.add_entry("A", "B", "en", "fr")
        temp_history.add_entry("C", "D", "en", "fr")
        assert len(temp_history.get_all()) == 2

        temp_history.clear_all()
        assert temp_history.get_all() == []
