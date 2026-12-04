"""Markov chain text generator for Features 2 and 4."""

from pathlib import Path
import random
import string

REPLY_WORD_COUNT = 15
DEFAULT_CORPUS_PATH = Path("data/alice.txt")
STRIP_PUNCTUATION = string.punctuation + "“”‘’—–…"
VALID_MODEL_TYPES = ("bigram", "trigram")
DEFAULT_MODEL_TYPE = "trigram"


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


def build_trigram_map(words: list[str]) -> dict[tuple[str, str, str], list[str]]:
    """Map each 3-word trigram tuple to the list of words that follow it."""
    successors: dict[tuple[str, str, str], list[str]] = {}
    if len(words) < 4:
        return successors

    for i in range(len(words) - 3):
        key = (words[i], words[i + 1], words[i + 2])
        next_word = words[i + 3]
        successors.setdefault(key, []).append(next_word)

    return successors


def _validate_model_type(model_type: str) -> str:
    """Validate that model_type is either 'bigram' or 'trigram'."""
    if model_type not in VALID_MODEL_TYPES:
        raise ValueError(
            f"model_type must be one of {VALID_MODEL_TYPES}, got {model_type!r}"
        )
    return model_type


class MarkovGenerator:
    """Bigram and trigram Markov text generator trained from plain text."""

    def __init__(
        self,
        text: str = "",
        seed: int | None = None,
        model_type: str = DEFAULT_MODEL_TYPE,
    ) -> None:
        self.model_type = _validate_model_type(model_type)
        self.words = clean_words(text)
        self.word_counts = count_words(self.words)
        self.successor_map = build_successor_map(self.words)
        self.trigram_map = build_trigram_map(self.words)
        self._rng = random.Random(seed)

    @classmethod
    def from_file(
        cls,
        path: Path | str = DEFAULT_CORPUS_PATH,
        seed: int | None = None,
        model_type: str = DEFAULT_MODEL_TYPE,
    ) -> "MarkovGenerator":
        """Load training text from path; return an empty generator if missing."""
        _validate_model_type(model_type)
        file_path = Path(path)
        try:
            text = file_path.read_text(encoding="utf-8")
        except OSError:
            text = ""
        return cls(text=text, seed=seed, model_type=model_type)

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

    def _choose_start_trigram(
        self,
        message: str,
        rng: random.Random,
    ) -> tuple[str, ...] | None:
        """Pick the first matching user trigram, or a random trigram via rng."""
        if not self.trigram_map:
            return self._choose_start_bigram(message, rng)

        user_words = clean_words(message)
        for i in range(len(user_words) - 2):
            trigram = (user_words[i], user_words[i + 1], user_words[i + 2])
            if trigram in self.trigram_map:
                return trigram

        return rng.choice(list(self.trigram_map.keys()))

    def generate_reply(
        self,
        message: str = "",
        word_count: int = REPLY_WORD_COUNT,
        seed: int | None = None,
        model_type: str | None = None,
    ) -> str | None:
        """Generate up to word_count words using bigram or trigram keys."""
        active_model = _validate_model_type(
            self.model_type if model_type is None else model_type
        )
        if word_count <= 0 or (not self.successor_map and not self.trigram_map):
            return None

        rng = random.Random(seed) if seed is not None else self._rng
        if active_model == "bigram":
            start: tuple[str, ...] | None = self._choose_start_bigram(message, rng)
        else:
            start = self._choose_start_trigram(message, rng)

        if start is None:
            return None

        result = list(start)[:word_count]
        while len(result) < word_count:
            choices: list[str] | None = None
            if active_model == "trigram" and len(result) >= 3:
                trigram_key = (result[-3], result[-2], result[-1])
                choices = self.trigram_map.get(trigram_key)
            if not choices:
                bigram_key = (result[-2], result[-1])
                choices = self.successor_map.get(bigram_key)
            if not choices:
                break
            result.append(rng.choice(choices))

        return " ".join(result)
