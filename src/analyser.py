"""Saved transcript history analyser for Feature 7."""

from collections import Counter
from pathlib import Path

try:
    from src.markov import clean_words
    from src.session import DEFAULT_HISTORY_DIR, ChatSession
except ModuleNotFoundError:
    from markov import clean_words
    from session import DEFAULT_HISTORY_DIR, ChatSession

DEFAULT_STOPWORDS_PATH = Path("data/stopwords.txt")
TOP_WORD_LIMIT = 10


def load_stopwords(path: Path | str = DEFAULT_STOPWORDS_PATH) -> set[str]:
    """Load stopwords (one per line) into a lowercase set."""
    stopwords: set[str] = set()
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                word = line.strip().lower()
                if word:
                    stopwords.add(word)
    except OSError:
        return set()
    return stopwords


def list_history_files(history_dir: Path | str = DEFAULT_HISTORY_DIR) -> list[Path]:
    """Return sorted .txt transcript files inside history_dir."""
    directory = Path(history_dir)
    if not directory.is_dir():
        return []
    return sorted(directory.glob("*.txt"))


def resolve_history_choice(
    choice: str,
    files: list[Path],
    history_dir: Path | str = DEFAULT_HISTORY_DIR,
) -> Path | None:
    """Resolve a 1-based menu number or filename to a transcript Path."""
    if not isinstance(choice, str):
        return None
    cleaned = choice.strip()
    if not cleaned:
        return None

    if cleaned.isdigit():
        index = int(cleaned)
        if 1 <= index <= len(files):
            return files[index - 1]
        return None

    for candidate in files:
        if candidate.name == cleaned:
            return candidate

    direct_in_dir = Path(history_dir) / cleaned
    if direct_in_dir.is_file():
        return direct_in_dir

    direct_path = Path(cleaned)
    if direct_path.is_file():
        return direct_path

    return None


def count_user_words(
    session: ChatSession,
    stopwords: set[str] | None = None,
) -> Counter[str]:
    """Count cleaned words across user turns only, optionally filtering stopwords."""
    counts: Counter[str] = Counter()
    ignored = stopwords if stopwords is not None else set()
    for speaker, text in session.turns:
        if speaker != "user":
            continue
        for word in clean_words(text):
            if word not in ignored:
                counts[word] += 1
    return counts


def top_words(
    counts: Counter[str],
    limit: int = TOP_WORD_LIMIT,
) -> list[tuple[str, int]]:
    """Return up to limit (word, count) pairs sorted by count desc, word asc."""
    if limit <= 0:
        return []
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:limit]


def analyse_transcript(
    path: Path | str,
    stopwords_path: Path | str = DEFAULT_STOPWORDS_PATH,
    ignore_stopwords: bool = True,
) -> list[tuple[str, int]]:
    """Load a transcript and return top user words with counts."""
    session = ChatSession().load(path)
    stopwords = load_stopwords(stopwords_path) if ignore_stopwords else set()
    counts = count_user_words(session, stopwords=stopwords)
    return top_words(counts, limit=TOP_WORD_LIMIT)


def run_analyser(
    history_dir: Path | str = DEFAULT_HISTORY_DIR,
    stopwords_path: Path | str = DEFAULT_STOPWORDS_PATH,
    target: str = "",
    ignore_stopwords: bool | None = None,
) -> None:
    """Interactively or directly analyse a saved transcript from history_dir."""
    files = list_history_files(history_dir)
    if not files:
        print("No saved transcripts found.")
        return

    if target:
        chosen = resolve_history_choice(target, files, history_dir)
    else:
        print("Saved transcripts:")
        for idx, file_path in enumerate(files, start=1):
            print(f"{idx}. {file_path.name}")
        try:
            choice = input("Choose a transcript by number or filename: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        chosen = resolve_history_choice(choice, files, history_dir)

    if chosen is None:
        print("Invalid transcript selection.")
        return

    if ignore_stopwords is None:
        try:
            answer = input("Ignore stopwords? (y/n) [y]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        ignore_stopwords = not answer.startswith("n")

    results = analyse_transcript(
        chosen,
        stopwords_path=stopwords_path,
        ignore_stopwords=ignore_stopwords,
    )
    if not results:
        print(f"No matching user words found in {chosen.name}.")
        return

    mode = "stopwords ignored" if ignore_stopwords else "all words"
    print(f"Top {TOP_WORD_LIMIT} user words in {chosen.name} ({mode}):")
    for rank, (word, count) in enumerate(results, start=1):
        print(f"{rank}. {word}: {count}")
