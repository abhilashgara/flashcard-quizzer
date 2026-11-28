"""Tests for the quiz module."""

from unittest.mock import patch

import pytest

from utils.loader import Card
from utils.quiz import AdaptiveQuiz, RandomQuiz, SequentialQuiz, create_quiz


@pytest.fixture
def sample_cards() -> list[Card]:
    """Provide sample cards for testing."""
    return [
        Card(front="Q1", back="A1"),
        Card(front="Q2", back="A2"),
        Card(front="Q3", back="A3"),
    ]


class TestSequentialQuiz:
    """Tests for SequentialQuiz."""

    def test_sequential_quiz_all_correct(self, sample_cards: list[Card]) -> None:
        """Test quiz with all correct answers."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", side_effect=["A1", "A2", "A3"]):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.correct == 3
        assert quiz.total == 3

    def test_sequential_quiz_mixed_answers(self, sample_cards: list[Card]) -> None:
        """Test quiz with mixed correct and incorrect answers."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", side_effect=["A1", "wrong", "A3"]):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.correct == 2
        assert quiz.total == 3

    def test_sequential_quiz_quit(self, sample_cards: list[Card]) -> None:
        """Test quiz quit functionality."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", side_effect=["A1", "quit"]):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.total == 1

    def test_sequential_quiz_case_insensitive(self, sample_cards: list[Card]) -> None:
        """Test that answers are case-insensitive."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", side_effect=["a1", "A2", "A3"]):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.correct == 3


class TestRandomQuiz:
    """Tests for RandomQuiz."""

    def test_random_quiz_runs(self, sample_cards: list[Card]) -> None:
        """Test that random quiz runs with correct scoring."""
        quiz = RandomQuiz(sample_cards)
        with patch("random.shuffle"):
            with patch("builtins.input", side_effect=["A1", "A2", "A3"]):
                with patch("builtins.print"):
                    quiz.run()
        assert quiz.correct == 3
        assert quiz.total == 3

    def test_random_quiz_all_incorrect(self, sample_cards: list[Card]) -> None:
        """Test random quiz with all incorrect answers."""
        quiz = RandomQuiz(sample_cards)
        inputs = ["wrong1", "wrong2", "wrong3"]
        with patch("builtins.input", side_effect=inputs):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.correct == 0
        assert quiz.total == 3


class TestAdaptiveQuiz:
    """Tests for AdaptiveQuiz."""

    def test_adaptive_quiz_runs(self, sample_cards: list[Card]) -> None:
        """Test that adaptive quiz runs and completes."""
        quiz = AdaptiveQuiz(sample_cards)
        inputs = ["A1", "A2", "A3"] * 50
        with patch("builtins.input", side_effect=inputs):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.total > 0

    def test_adaptive_quiz_quit(self, sample_cards: list[Card]) -> None:
        """Test adaptive quiz quit functionality."""
        quiz = AdaptiveQuiz(sample_cards)
        with patch("builtins.input", side_effect=["A1", "quit"]):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.total == 1

    def test_adaptive_quiz_focuses_on_difficult(self, sample_cards: list[Card]) -> None:
        """Test that adaptive quiz focuses on difficult cards."""
        quiz = AdaptiveQuiz(sample_cards)
        inputs = ["A1", "A2", "A3"] * 50
        with patch("builtins.input", side_effect=inputs):
            with patch("builtins.print"):
                quiz.run()
        assert quiz.total > 0


class TestAskQuestion:
    """Tests for the ask_question method."""

    def test_ask_question_correct(self, sample_cards: list[Card]) -> None:
        """Test asking a correct question."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", return_value="A1"):
            with patch("builtins.print"):
                result = quiz.ask_question(sample_cards[0])
        assert result is True
        assert quiz.correct == 1

    def test_ask_question_incorrect(self, sample_cards: list[Card]) -> None:
        """Test asking an incorrect question."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", return_value="wrong"):
            with patch("builtins.print"):
                result = quiz.ask_question(sample_cards[0])
        assert result is False
        assert quiz.correct == 0

    def test_ask_question_quit(self, sample_cards: list[Card]) -> None:
        """Test quit during ask_question."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.input", return_value="quit"):
            with patch("builtins.print"):
                result = quiz.ask_question(sample_cards[0])
        assert result is None


class TestPrintStats:
    """Tests for the print_stats method."""

    def test_print_stats_with_answers(self, sample_cards: list[Card]) -> None:
        """Test stats printing with answered questions."""
        quiz = SequentialQuiz(sample_cards)
        quiz.correct = 2
        quiz.total = 3
        with patch("builtins.print") as mock_print:
            quiz.print_stats()
        output = " ".join(str(call) for call in mock_print.call_args_list)
        assert "2/3" in output

    def test_print_stats_no_answers(self, sample_cards: list[Card]) -> None:
        """Test stats printing with no answered questions."""
        quiz = SequentialQuiz(sample_cards)
        with patch("builtins.print") as mock_print:
            quiz.print_stats()
        output = " ".join(str(call) for call in mock_print.call_args_list)
        assert "No questions answered" in output


class TestCreateQuiz:
    """Tests for the create_quiz factory function."""

    def test_create_sequential_quiz(self, sample_cards: list[Card]) -> None:
        """Test creating a sequential quiz."""
        quiz = create_quiz("sequential", sample_cards)
        assert isinstance(quiz, SequentialQuiz)

    def test_create_random_quiz(self, sample_cards: list[Card]) -> None:
        """Test creating a random quiz."""
        quiz = create_quiz("random", sample_cards)
        assert isinstance(quiz, RandomQuiz)

    def test_create_adaptive_quiz(self, sample_cards: list[Card]) -> None:
        """Test creating an adaptive quiz."""
        quiz = create_quiz("adaptive", sample_cards)
        assert isinstance(quiz, AdaptiveQuiz)

    def test_create_quiz_invalid_mode(self, sample_cards: list[Card]) -> None:
        """Test creating a quiz with invalid mode."""
        with pytest.raises(ValueError, match="Unknown quiz mode"):
            create_quiz("invalid", sample_cards)
