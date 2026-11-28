"""Tests for the flashcard loader module."""

import json
import tempfile
from pathlib import Path

import pytest

from utils.loader import load_cards


def test_load_cards_array_format() -> None:
    """Test loading cards from array format JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(
            [
                {"front": "What is 2+2?", "back": "4"},
                {"front": "Capital of France?", "back": "Paris"},
            ],
            f,
        )
        f.flush()

        cards = load_cards(f.name)
        assert len(cards) == 2
        assert cards[0]["front"] == "What is 2+2?"
        assert cards[0]["back"] == "4"
        assert cards[1]["front"] == "Capital of France?"
        assert cards[1]["back"] == "Paris"

        Path(f.name).unlink()


def test_load_cards_object_format() -> None:
    """Test loading cards from object format JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(
            {
                "cards": [
                    {"front": "What is 5+5?", "back": "10"},
                    {"front": "Capital of Japan?", "back": "Tokyo"},
                ]
            },
            f,
        )
        f.flush()

        cards = load_cards(f.name)
        assert len(cards) == 2
        assert cards[0]["front"] == "What is 5+5?"
        assert cards[0]["back"] == "10"

        Path(f.name).unlink()


def test_load_cards_file_not_found() -> None:
    """Test that FileNotFoundError is raised for missing files."""
    with pytest.raises(FileNotFoundError):
        load_cards("/nonexistent/file.json")


def test_load_cards_invalid_json() -> None:
    """Test that JSONDecodeError is handled for invalid JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        f.write("{ invalid json }")
        f.flush()

        with pytest.raises(json.JSONDecodeError):
            load_cards(f.name)

        Path(f.name).unlink()


def test_load_cards_invalid_format() -> None:
    """Test that ValueError is raised for unrecognized format."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({"data": "something"}, f)
        f.flush()

        with pytest.raises(ValueError, match="JSON must be an array"):
            load_cards(f.name)

        Path(f.name).unlink()


def test_load_cards_missing_fields() -> None:
    """Test that ValueError is raised if cards lack required fields."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([{"front": "Question"}], f)
        f.flush()

        with pytest.raises(ValueError, match="'front' and 'back' fields"):
            load_cards(f.name)

        Path(f.name).unlink()


def test_load_cards_type_conversion() -> None:
    """Test that card fields are converted to strings."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([{"front": 123, "back": 456}], f)
        f.flush()

        cards = load_cards(f.name)
        assert isinstance(cards[0]["front"], str)
        assert isinstance(cards[0]["back"], str)
        assert cards[0]["front"] == "123"

        Path(f.name).unlink()


def test_load_cards_empty_array() -> None:
    """Test loading an empty array of cards."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([], f)
        f.flush()

        cards = load_cards(f.name)
        assert cards == []

        Path(f.name).unlink()
