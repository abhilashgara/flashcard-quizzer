"""Quiz modes for the Flashcard Quizzer."""

import random
from typing import Dict, List, Optional

from utils.loader import Card


class QuizMode:
    """Base class for quiz modes."""

    def __init__(self, cards: List[Card]) -> None:
        """Initialize with a list of cards."""
        self.cards = cards
        self.correct = 0
        self.total = 0

    def run(self) -> None:
        """Run the quiz. Must be implemented by subclasses."""
        raise NotImplementedError

    def ask_question(self, card: Card) -> Optional[bool]:
        """Ask a single question and return True if answered correctly."""
        print(f"\nQuestion: {card['front']}")
        user_answer = input("Your answer (or 'quit' to exit): ").strip()

        if user_answer.lower() == "quit":
            return None

        correct_answer = card["back"].lower()
        user_ans_lower = user_answer.lower()

        is_correct = user_ans_lower == correct_answer
        if is_correct:
            print("✓ Correct!")
            self.correct += 1
        else:
            print(f"✗ Incorrect. The answer is: {card['back']}")

        self.total += 1
        return is_correct

    def print_stats(self) -> None:
        """Print quiz statistics."""
        if self.total == 0:
            print("\nNo questions answered.")
            return

        percentage = (self.correct / self.total) * 100
        print("\n--- Quiz Complete ---")
        print(f"Score: {self.correct}/{self.total} ({percentage:.1f}%)")


class SequentialQuiz(QuizMode):
    """Quiz cards in sequential order."""

    def run(self) -> None:
        """Run through cards sequentially."""
        print(f"Starting sequential quiz with {len(self.cards)} cards...\n")
        for card in self.cards:
            result = self.ask_question(card)
            if result is None:
                break
        self.print_stats()


class RandomQuiz(QuizMode):
    """Quiz cards in random order."""

    def run(self) -> None:
        """Run through cards in random order."""
        shuffled = self.cards.copy()
        random.shuffle(shuffled)
        print(f"Starting random quiz with {len(self.cards)} cards...\n")
        for card in shuffled:
            result = self.ask_question(card)
            if result is None:
                break
        self.print_stats()


class AdaptiveQuiz(QuizMode):
    """Quiz that focuses on difficult cards."""

    def run(self) -> None:
        """Run adaptive quiz focusing on cards the user struggles with."""
        print(f"Starting adaptive quiz with {len(self.cards)} cards...\n")
        performance: Dict[int, int] = {i: 0 for i in range(len(self.cards))}
        mastered: set[int] = set()
        max_rounds = len(self.cards) * 5

        for _ in range(max_rounds):
            if len(mastered) >= len(self.cards):
                break

            struggling = [i for i in range(len(self.cards)) if i not in mastered]

            if not struggling:
                break

            random.shuffle(struggling)
            for idx in struggling[:3]:
                card = self.cards[idx]
                result = self.ask_question(card)

                if result is None:
                    self.print_stats()
                    return

                performance[idx] += 1 if result else -1

                if performance[idx] >= 2:
                    mastered.add(idx)

        self.print_stats()


def create_quiz(mode: str, cards: List[Card]) -> QuizMode:
    """Factory function to create a quiz mode."""
    if mode == "sequential":
        return SequentialQuiz(cards)
    elif mode == "random":
        return RandomQuiz(cards)
    elif mode == "adaptive":
        return AdaptiveQuiz(cards)
    else:
        raise ValueError(f"Unknown quiz mode: {mode}")
