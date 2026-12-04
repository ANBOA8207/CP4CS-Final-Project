"""Markov chain text generator for Feature 2."""

from pathlib import Path
import random
import string

REPLY_WORD_COUNT = 15
DEFAULT_CORPUS_PATH = Path("data/alice.txt")
STRIP_PUNCTUATION = string.punctuation + "“”‘’—–…"


def clean_words(text: str) -> list[str]:
    """Split text on whitespace, lowercase words, and strip end punctuation."""
    if not isinstance(text, str):
        return []

    cleaned: list[str] = []
    for token in text.split():
        word = token.lower().strip(STRIP_PUNCTUATION)
        if word:
            cleaned.append(word)
    return cleaned


# STUDENT WRITES: word counting
def count_words(words: list[str]) -> dict[str, int]:
    """Count how many times each word appears in words."""
    counts: dict[str, int] = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    return counts


# STUDENT WRITES: successor map construction
def build_successor_map(words: list[str]) -> dict[tuple[str, str], list[str]]:
    """Map each 2-word bigram tuple to the list of words that follow it."""
    successors: dict[tuple[str, str], list[str]] = {}
    if len(words) < 3:
        return successors

    for i in range(len(words) - 2):
        key = (words[i], words[i + 1])
        next_word = words[i + 2]
        successors.setdefault(key, []).append(next_word)

    return successors


class MarkovGenerator:
    """Bigram Markov text generator trained from plain text."""

    def __init__(self, text: str = "", seed: int | None = None) -> None:
        self.words = clean_words(text)
        self.word_counts = count_words(self.words)
        self.successor_map = build_successor_map(self.words)
        self._rng = random.Random(seed)

    @classmethod
    def from_file(
        cls,
        path: Path | str = DEFAULT_CORPUS_PATH,
        seed: int | None = None,
    ) -> "MarkovGenerator":
        """Load training text from path; return an empty generator if missing."""
        file_path = Path(path)
        try:
            text = file_path.read_text(encoding="utf-8")
        except OSError:
            text = ""
        return cls(text=text, seed=seed)

    def _choose_start_bigram(
        self,
        message: str,
        rng: random.Random,
    ) -> tuple[str, str] | None:
        """Pick the first matching user bigram, or a random bigram via rng."""
        if not self.successor_map:
            return None

        user_words = clean_words(message)
        for i in range(len(user_words) - 1):
            pair = (user_words[i], user_words[i + 1])
            if pair in self.successor_map:
                return pair

        return rng.choice(list(self.successor_map.keys()))

    def generate_reply(
        self,
        message: str = "",
        word_count: int = REPLY_WORD_COUNT,
        seed: int | None = None,
    ) -> str | None:
        """Generate up to word_count words using the bigram successor map."""
        if word_count <= 0 or not self.successor_map:
            return None

        rng = random.Random(seed) if seed is not None else self._rng
        start = self._choose_start_bigram(message, rng)
        if start is None:
            return None

        result = list(start)[:word_count]
        while len(result) < word_count:
            key = (result[-2], result[-1])
            choices = self.successor_map.get(key)
            if not choices:
                break
            result.append(rng.choice(choices))

        return " ".join(result)
