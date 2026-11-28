"""Load flashcard decks from JSON files supporting two formats."""

import json
from pathlib import Path
from typing import List, TypedDict


class Card(TypedDict):
    """A flashcard with front and back sides."""

    front: str
    back: str


def load_cards(file_path: str) -> List[Card]:
    """Load flashcards from a JSON file.

    Supports two formats:
    - Array format: [{"front": "...", "back": "..."}]
    - Object format: {"cards": [{"front": "...", "back": "..."}]}

    Args:
        file_path: Path to the JSON file.

    Returns:
        List of Card dictionaries.

    Raises:
        FileNotFoundError: If the file doesn't exist.
        json.JSONDecodeError: If the file is not valid JSON.
        ValueError: If the file format is not recognized.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        cards = data
    elif isinstance(data, dict) and "cards" in data:
        cards = data["cards"]
    else:
        raise ValueError("JSON must be an array or object with 'cards' key")

    for card in cards:
        if not isinstance(card, dict) or "front" not in card or "back" not in card:
            raise ValueError("Each card must have 'front' and 'back' fields")

    return [Card(front=str(c["front"]), back=str(c["back"])) for c in cards]
