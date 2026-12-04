"""Spell checker using a set-backed word list and length-indexed difflib."""

import difflib
from pathlib import Path

try:
    from src.markov import clean_words
except ModuleNotFoundError:
    from markov import clean_words

DEFAULT_WORDS_PATH = Path("data/words.txt")
SIMILARITY_CUTOFF = 0.6
MAX_LENGTH_DIFF = 2


# STUDENT WRITES: loading the word list
def load_word_list(path: Path | str = DEFAULT_WORDS_PATH) -> set[str]:
    """Load one word per line from path into a lowercase set of words."""
    words: set[str] = set()
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                word = line.strip().lower()
                if word:
                    words.add(word)
    except OSError:
        return set()
    return words


# STUDENT WRITES: membership check
def is_known_word(word: str, known_words: set[str]) -> bool:
    """Return True if normalized word exists in the known_words set."""
    if not isinstance(word, str):
        return False
    cleaned = word.strip().lower()
    return bool(cleaned) and cleaned in known_words


def format_suggestions(suggestions: list[tuple[str, str]]) -> str | None:
    """Format (unknown_word, suggestion) pairs for terminal output."""
    if not suggestions:
        return None
    pairs = ", ".join(f"'{word}' -> '{cand}'" for word, cand in suggestions)
    label = "Spelling suggestion" if len(suggestions) == 1 else "Spelling suggestions"
    return f"{label}: {pairs}"


class SpellChecker:
    """Checks messages against a set of known words and suggests close matches."""

    def __init__(
        self,
        known_words: set[str] | None = None,
        extra_words: set[str] | None = None,
    ) -> None:
        self.known_words: set[str] = (
            set(known_words) if known_words is not None else set()
        )
        if extra_words:
            self.known_words.update(
                word.strip().lower()
                for word in extra_words
                if isinstance(word, str) and word.strip()
            )
        # Pre-group sorted words by length so lookup compares only similar lengths.
        self._words_by_length: dict[int, list[str]] = {}
        for word in sorted(self.known_words):
            self._words_by_length.setdefault(len(word), []).append(word)

    @classmethod
    def from_file(
        cls,
        path: Path | str = DEFAULT_WORDS_PATH,
        extra_words: set[str] | None = None,
    ) -> "SpellChecker":
        """Create a SpellChecker loaded from a word list file."""
        return cls(load_word_list(path), extra_words=extra_words)

    def suggest_word(self, word: str) -> str | None:
        """Return the closest known word within +/- 2 length and cutoff=0.6."""
        if not self.known_words or not isinstance(word, str):
            return None

        target = word.strip().lower()
        if not target:
            return None

        min_len = max(1, len(target) - MAX_LENGTH_DIFF)
        max_len = len(target) + MAX_LENGTH_DIFF
        candidates: list[str] = []
        for length in range(min_len, max_len + 1):
            candidates.extend(self._words_by_length.get(length, ()))

        if not candidates:
            return None

        matches = difflib.get_close_matches(
            target,
            candidates,
            n=1,
            cutoff=SIMILARITY_CUTOFF,
        )
        return matches[0] if matches else None

    def check_message(self, message: str) -> list[tuple[str, str]]:
        """Return (unknown_word, suggestion) pairs for unknown alphabetic words."""
        if not self.known_words:
            return []

        tokens = clean_words(message)
        seen: set[str] = set()
        suggestions: list[tuple[str, str]] = []
        for token in tokens:
            if not token.isalpha() or token in seen:
                continue
            seen.add(token)
            if not is_known_word(token, self.known_words):
                suggestion = self.suggest_word(token)
                if suggestion is not None:
                    suggestions.append((token, suggestion))

        return suggestions
