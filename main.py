"""Entry point for the Flashcard Quizzer CLI."""

import sys

import click

from utils.loader import load_cards
from utils.quiz import create_quiz


@click.command()
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["sequential", "random", "adaptive"], case_sensitive=False),
    default="sequential",
    help="Quiz mode: sequential, random, or adaptive",
)
@click.option(
    "--file",
    "-f",
    type=click.Path(exists=True),
    default="data/glossary.json",
    help="Path to the JSON flashcard file",
)
def main(mode: str, file: str) -> None:
    """Flashcard Quizzer - Quiz yourself with flashcards from JSON files."""
    try:
        cards = load_cards(file)
        if not cards:
            click.echo("Error: No cards found in the file.", err=True)
            sys.exit(1)

        quiz = create_quiz(mode.lower(), cards)
        quiz.run()

    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
