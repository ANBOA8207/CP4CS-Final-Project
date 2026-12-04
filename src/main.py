# CS 212 Final Project: Chat App
# Student: Angel Brakoh Ofori-Atta
# Help received: Claude gave me guidance, reviewed and explained the spec drafts. In the assignment, some parts are marked STUDENT WRITES. These are the rule table and find_reply, count_words and build_successor_map, save and load, and the word list loading and membership check. Antigravity aided me to write these sections and explain them to my understanding so I can explan the code myself.
# Tools used: Antigravity (Gemini 4 Hydrogen (Medium)), Claude, Terminal, Git, GitHub
# Extension: 01-persistent-user-name (remembers name and last mood across sessions), 02-colours-and-commands (terminal colours and /help, /clear, /history), 03-ghana-flavour (Twi and Ewe greetings and Ghanaian phrases)

"""CLI entry point for the CS 212 Chat App."""

import argparse
from collections.abc import Callable
from pathlib import Path
import re

try:
    from src.analyser import load_stopwords, run_analyser
    from src.cli_ui import (
        format_bot_line,
        format_prompt,
        handle_slash_command,
        parse_slash_command,
        should_use_color,
    )
    from src.ghana_rules import GHANA_WORDS
    from src.markov import DEFAULT_MODEL_TYPE, VALID_MODEL_TYPES, MarkovGenerator
    from src.mood import MoodResponder
    from src.responder import RULES, find_reply
    from src.session import (
        DEFAULT_HISTORY_DIR,
        ChatSession,
        build_history_path,
        extract_user_name,
    )
    from src.spellcheck import SpellChecker, format_suggestions
    from src.user_profile import (
        DEFAULT_PROFILE_PATH,
        UserProfile,
        build_startup_lines,
        compute_session_mood,
        extract_startup_name,
        load_profile,
        normalize_name,
        save_profile,
    )
except ModuleNotFoundError:
    from analyser import load_stopwords, run_analyser
    from cli_ui import (
        format_bot_line,
        format_prompt,
        handle_slash_command,
        parse_slash_command,
        should_use_color,
    )
    from ghana_rules import GHANA_WORDS
    from markov import DEFAULT_MODEL_TYPE, VALID_MODEL_TYPES, MarkovGenerator
    from mood import MoodResponder
    from responder import RULES, find_reply
    from session import (
        DEFAULT_HISTORY_DIR,
        ChatSession,
        build_history_path,
        extract_user_name,
    )
    from spellcheck import SpellChecker, format_suggestions
    from user_profile import (
        DEFAULT_PROFILE_PATH,
        UserProfile,
        build_startup_lines,
        compute_session_mood,
        extract_startup_name,
        load_profile,
        normalize_name,
        save_profile,
    )


def is_exit_command(message: str) -> bool:
    """Return True when message is a standalone 'bye' or 'goodbye' command."""
    if not isinstance(message, str):
        return False
    return bool(
        re.fullmatch(r"(?:bye|goodbye)[!.]*", message.strip(), re.IGNORECASE)
    )


def _matches_any_rule(message: str) -> bool:
    """Return True if message matches any rule pattern or exit command."""
    if is_exit_command(message):
        return True
    if not isinstance(message, str) or not message.strip():
        return False
    return any(re.search(pattern, message, re.IGNORECASE) for pattern in RULES)


def _generate_turn_reply(
    user_input: str,
    awaiting_name: bool,
    session: ChatSession,
    stopwords: set[str],
    fallback_fn: Callable[[str], str | None],
) -> tuple[str, str | None]:
    """Compute reply and optional newly captured startup name for one turn."""
    if awaiting_name:
        explicit = extract_user_name(user_input)
        if explicit is not None:
            name = normalize_name(explicit)
            return f"Nice to meet you, {name}.", name

        if not _matches_any_rule(user_input):
            startup_name = extract_startup_name(user_input, stopwords=stopwords)
            if startup_name is not None:
                return f"Nice to meet you, {startup_name}.", startup_name

    reply = find_reply(
        user_input,
        fallback_fn=fallback_fn,
        user_name=session.user_name,
    )
    return reply, None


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
    profile_path: Path | str | None = DEFAULT_PROFILE_PATH,
) -> None:
    """Run the interactive terminal chat loop."""
    generator = MarkovGenerator.from_file(model_type=model_type)
    spell_checker = SpellChecker.from_file(extra_words=GHANA_WORDS)
    mood_responder = MoodResponder()
    session = ChatSession()

    profile = UserProfile()
    stopwords: set[str] = set()
    awaiting_name = False
    if profile_path is not None:
        profile = load_profile(profile_path)
        stopwords = load_stopwords()
        session.user_name = profile.user_name
        awaiting_name = profile.user_name is None

    def fallback_reply(message: str) -> str:
        mood_reply = mood_responder.choose_reply(message)
        markov_reply = generator.generate_reply(message)
        return f"{mood_reply} {markov_reply}" if markov_reply else mood_reply

    use_color = should_use_color()

    print(
        f"Model keys - bigram: {len(generator.successor_map)}, "
        f"trigram: {len(generator.trigram_map)} (active: {generator.model_type})"
    )
    print("Chat Bot ready. Type 'bye' or 'goodbye' to exit.")
    if profile_path is not None:
        for line in build_startup_lines(profile):
            print(format_bot_line(line.removeprefix("Bot: "), use_color))

    while True:
        try:
            user_input = input(format_prompt(use_color))
        except (EOFError, KeyboardInterrupt):
            print()
            break

        command = parse_slash_command(user_input)
        if command is not None:
            cmd_output = handle_slash_command(command, session, use_color=use_color)
            if command == "clear" and use_color:
                print(cmd_output, end="")
            else:
                print(cmd_output)
            continue

        suggestion_line = format_suggestions(spell_checker.check_message(user_input))
        if suggestion_line:
            print(suggestion_line)

        reply, startup_name = _generate_turn_reply(
            user_input,
            awaiting_name=awaiting_name,
            session=session,
            stopwords=stopwords,
            fallback_fn=fallback_reply,
        )
        awaiting_name = False

        session.add_turn("user", user_input)
        session.add_turn("bot", reply)
        if startup_name is not None:
            session.user_name = startup_name

        if profile_path is not None and session.user_name:
            normalized = normalize_name(session.user_name)
            session.user_name = normalized
            if normalized != profile.user_name:
                profile.user_name = normalized
                save_profile(profile, profile_path)

        print(format_bot_line(reply, use_color))

        if is_exit_command(user_input):
            saved_path = session.save(build_history_path(history_dir))
            print(f"Session saved to {saved_path}")
            if profile_path is not None:
                profile.last_mood = compute_session_mood(session)
                save_profile(profile, profile_path)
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
