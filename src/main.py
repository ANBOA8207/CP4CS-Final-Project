# CS 212 Final Project: Chat App
# Student: Angel Brakoh Ofori-Atta
# Help received: none
# Tools used: Antigravity, Gemini 4 Hydrogen (High)
# Extension: 01-persistent-user-name (ask and remember user's name across sessions)

"""CLI entry point for the CS 212 Chat App."""

import argparse
from pathlib import Path
import re

try:
    from src.analyser import run_analyser
    from src.markov import DEFAULT_MODEL_TYPE, VALID_MODEL_TYPES, MarkovGenerator
    from src.mood import MoodResponder
    from src.responder import find_reply
    from src.session import DEFAULT_HISTORY_DIR, ChatSession, build_history_path
    from src.spellcheck import SpellChecker, format_suggestions
except ModuleNotFoundError:
    from analyser import run_analyser
    from markov import DEFAULT_MODEL_TYPE, VALID_MODEL_TYPES, MarkovGenerator
    from mood import MoodResponder
    from responder import find_reply
    from session import DEFAULT_HISTORY_DIR, ChatSession, build_history_path
    from spellcheck import SpellChecker, format_suggestions


def is_exit_command(message: str) -> bool:
    """Return True when message is a standalone 'bye' or 'goodbye' command."""
    if not isinstance(message, str):
        return False
    return bool(
        re.fullmatch(r"(?:bye|goodbye)[!.]*", message.strip(), re.IGNORECASE)
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for the chat app."""
    parser = argparse.ArgumentParser(description="CS 212 Chat App")
    parser.add_argument(
        "--model",
        choices=VALID_MODEL_TYPES,
        default=DEFAULT_MODEL_TYPE,
        help="Markov model order to use when no rule matches.",
    )
    parser.add_argument(
        "--analyse",
        nargs="?",
        const="",
        default=None,
        metavar="FILENAME",
        help="Analyse a saved transcript from history/ instead of starting chat.",
    )
    parser.add_argument(
        "--include-stopwords",
        action="store_true",
        help="Include common stopwords when running --analyse.",
    )
    return parser.parse_args(argv)


def run_chat(
    history_dir: Path | str = DEFAULT_HISTORY_DIR,
    model_type: str = DEFAULT_MODEL_TYPE,
) -> None:
    """Run the interactive terminal chat loop."""
    generator = MarkovGenerator.from_file(model_type=model_type)
    spell_checker = SpellChecker.from_file()
    mood_responder = MoodResponder()
    session = ChatSession()

    def fallback_reply(message: str) -> str:
        mood_reply = mood_responder.choose_reply(message)
        markov_reply = generator.generate_reply(message)
        return f"{mood_reply} {markov_reply}" if markov_reply else mood_reply

    print(
        f"Model keys - bigram: {len(generator.successor_map)}, "
        f"trigram: {len(generator.trigram_map)} (active: {generator.model_type})"
    )
    print("Chat Bot ready. Type 'bye' or 'goodbye' to exit.")
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        suggestion_line = format_suggestions(spell_checker.check_message(user_input))
        if suggestion_line:
            print(suggestion_line)

        reply = find_reply(
            user_input,
            fallback_fn=fallback_reply,
            user_name=session.user_name,
        )
        session.add_turn("user", user_input)
        session.add_turn("bot", reply)
        print(f"Bot: {reply}")

        if is_exit_command(user_input):
            saved_path = session.save(build_history_path(history_dir))
            print(f"Session saved to {saved_path}")
            break


if __name__ == "__main__":
    cli_args = parse_args()
    if cli_args.analyse is not None:
        run_analyser(
            target=cli_args.analyse,
            ignore_stopwords=False if cli_args.include_stopwords else None,
        )
    else:
        run_chat(model_type=cli_args.model)
