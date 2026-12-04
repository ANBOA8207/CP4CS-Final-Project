"""Terminal ANSI colours and pre-rule slash commands for Extension 2."""

from collections.abc import Mapping
import os
import re
import sys
from typing import TextIO

try:
    from src.session import ChatSession
except ModuleNotFoundError:
    from session import ChatSession

RESET = "\x1b[0m"
USER_LABEL_COLOR = "\x1b[36m"
BOT_LABEL_COLOR = "\x1b[1;32m"
BOT_TEXT_COLOR = "\x1b[33m"
CLEAR_SCREEN_ANSI = "\x1b[2J\x1b[H"

COMMAND_PATTERN = re.compile(r"^\s*/([A-Za-z][A-Za-z0-9_-]*)\s*$")
HELP_TEXT = "\n".join(
    [
        "Available commands:",
        "  /help     - Show this command list",
        "  /clear    - Clear the terminal screen",
        "  /history  - Show turns in the current session",
        "  bye       - Save and exit the chat",
    ]
)


def should_use_color(
    stream: TextIO | None = None,
    environ: Mapping[str, str] | None = None,
) -> bool:
    """Enable ANSI colours only when stream is a TTY and NO_COLOR is unset."""
    target_stream = sys.stdout if stream is None else stream
    env = os.environ if environ is None else environ
    is_tty = bool(getattr(target_stream, "isatty", lambda: False)())
    return is_tty and not env.get("NO_COLOR", "")


def format_prompt(use_color: bool) -> str:
    """Format the 'You: ' input prompt with optional ANSI colour."""
    if use_color:
        return f"{USER_LABEL_COLOR}You: {RESET}"
    return "You: "


def format_bot_line(reply: str, use_color: bool) -> str:
    """Format a 'Bot: <reply>' line with distinct label and reply colours."""
    if use_color:
        return f"{BOT_LABEL_COLOR}Bot:{RESET} {BOT_TEXT_COLOR}{reply}{RESET}"
    return f"Bot: {reply}"


def parse_slash_command(message: str) -> str | None:
    """Return lowercased command name for standalone '/cmd', else None."""
    if not isinstance(message, str):
        return None
    match = COMMAND_PATTERN.fullmatch(message)
    if match:
        return match.group(1).lower()
    return None


def handle_slash_command(
    command: str,
    session: ChatSession,
    use_color: bool = False,
) -> str:
    """Execute a slash command without mutating session state."""
    if command == "help":
        return HELP_TEXT
    if command == "clear":
        return CLEAR_SCREEN_ANSI if use_color else "Screen cleared."
    if command == "history":
        if not session.turns:
            return "No turns in this session yet."
        return "\n".join(
            f"{idx}. {speaker}: {text}"
            for idx, (speaker, text) in enumerate(session.turns, start=1)
        )
    return f"Unknown command '/{command}'. Type /help to see available commands."
