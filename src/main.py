# CS 212 Final Project: Chat App
# Student: Angel Brakoh Ofori-Atta
# Help received: none
# Tools used: Antigravity, Gemini 4 Hydrogen (High)
# Extension: 01-persistent-user-name (ask and remember user's name across sessions)

"""CLI entry point for the CS 212 Chat App."""

from pathlib import Path
import re

try:
    from src.markov import MarkovGenerator
    from src.responder import find_reply
    from src.session import DEFAULT_HISTORY_DIR, ChatSession, build_history_path
except ModuleNotFoundError:
    from markov import MarkovGenerator
    from responder import find_reply
    from session import DEFAULT_HISTORY_DIR, ChatSession, build_history_path


def is_exit_command(message: str) -> bool:
    """Return True when message is a standalone 'bye' or 'goodbye' command."""
    if not isinstance(message, str):
        return False
    return bool(
        re.fullmatch(r"(?:bye|goodbye)[!.]*", message.strip(), re.IGNORECASE)
    )


def run_chat(history_dir: Path | str = DEFAULT_HISTORY_DIR) -> None:
    """Run the interactive terminal chat loop."""
    generator = MarkovGenerator.from_file()
    session = ChatSession()
    print("Chat Bot ready. Type 'bye' or 'goodbye' to exit.")
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        reply = find_reply(
            user_input,
            fallback_fn=generator.generate_reply,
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
    run_chat()
