"""Conversation memory and transcript persistence for Feature 3."""

from datetime import datetime
from pathlib import Path
import re

DEFAULT_HISTORY_DIR = Path("history")
VALID_SPEAKERS = ("user", "bot")
NAME_CAPTURE_PATTERN = re.compile(
    r"\bmy name is ([A-Za-z][A-Za-z'-]*)",
    re.IGNORECASE,
)


def extract_user_name(message: str) -> str | None:
    """Return the user's name if introduced via 'my name is ...', else None."""
    if not isinstance(message, str):
        return None
    match = NAME_CAPTURE_PATTERN.search(message)
    if match:
        return match.group(1)
    return None


def build_history_path(
    history_dir: Path | str = DEFAULT_HISTORY_DIR,
    now: datetime | None = None,
) -> Path:
    """Build a timestamped transcript path like history/session-YYYY-MM-DD-HHMM.txt."""
    timestamp = now or datetime.now()
    filename = timestamp.strftime("session-%Y-%m-%d-%H%M.txt")
    return Path(history_dir) / filename


class ChatSession:
    """Stores conversation turns and remembers the user's name."""

    def __init__(self) -> None:
        self.turns: list[tuple[str, str]] = []
        self.user_name: str | None = None

    def add_turn(self, speaker: str, text: str) -> None:
        """Record a single ('user' or 'bot') turn and update user_name if given."""
        if speaker not in VALID_SPEAKERS:
            raise ValueError(f"Speaker must be 'user' or 'bot', got {speaker!r}")

        # Keep one turn per line when saved to plain text.
        clean_text = " ".join(text.splitlines()) if ("\n" in text or "\r" in text) else text
        self.turns.append((speaker, clean_text))

        if speaker == "user":
            name = extract_user_name(clean_text)
            if name is not None:
                self.user_name = name

    # STUDENT WRITES: save transcript to file
    def save(self, path: Path | str) -> Path:
        """Write the transcript to path as '<speaker>: <text>' lines."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as handle:
            for speaker, text in self.turns:
                handle.write(f"{speaker}: {text}\n")
        return target

    # STUDENT WRITES: load transcript from file
    def load(self, path: Path | str) -> "ChatSession":
        """Read a saved transcript file into this session, replacing prior turns."""
        source = Path(path)
        with source.open("r", encoding="utf-8") as handle:
            raw_lines = handle.readlines()

        self.turns = []
        self.user_name = None
        for raw_line in raw_lines:
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue
            if ": " not in line:
                continue
            speaker, text = line.split(": ", 1)
            if speaker in VALID_SPEAKERS:
                self.add_turn(speaker, text)

        return self
