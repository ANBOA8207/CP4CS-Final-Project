# Feature 7: History Analyser — Plan

## Architecture & Files
- `data/stopwords.txt` — MIT-licensed English stopwords list (`stopwords-iso/stopwords-en`, 1,298 entries), one word per line.
- `data/SOURCES.md` — Attribution record for `data/stopwords.txt` (credited to `stopwords-iso contributors`, MIT License confirmed from the repository `LICENSE`).
- `src/analyser.py` — Implements `DEFAULT_STOPWORDS_PATH`, `TOP_WORD_LIMIT`, `load_stopwords()`, `list_history_files()`, `resolve_history_choice()`, `count_user_words()`, `top_words()`, `analyse_transcript()`, and `run_analyser()`, using `try ... except ModuleNotFoundError` imports matching the rest of `src/`.
- `src/main.py` — Extends `parse_args()` with `--analyse` (`nargs="?"`, `const=""`, `default=None`) and `--include-stopwords` (`action="store_true"`), routing `--analyse` runs to `run_analyser()` instead of `run_chat()`.
- `tests/test_history_analyser.py` — `unittest` suite testing transcript listing, selection by number and by filename, user-turns-only counting, stopword filtering on/off, top-10 ranking and alphabetical tie-breaking, missing files/empty transcripts, and CLI `--analyse` integration using `tempfile.TemporaryDirectory` (never touching real `history/` files).

Only Python Standard Library modules (`argparse`, `collections.Counter`, `pathlib`, `unittest`) plus existing `ChatSession` (`src/session.py`) and `clean_words()` (`src/markov.py`) are used, per `specs/constitution/tech-stack.md`.

## `STUDENT WRITES` Status
- Feature 7 introduces no new `STUDENT WRITES` sections in `ASSIGNMENT.md`.
- It reuses Feature 3's `STUDENT WRITES` `ChatSession.load()` method to read transcripts from `history/`.

---

## Analyser Design (`src/analyser.py`)
- **Constants:**
  - `DEFAULT_STOPWORDS_PATH = Path("data/stopwords.txt")`
  - `TOP_WORD_LIMIT = 10`
- **Functions:**
  - `load_stopwords(path: Path | str = DEFAULT_STOPWORDS_PATH) -> set[str]`:
    - Reads lines from `path` in UTF-8, strips whitespace, lowercases, ignores empty lines, returns a `set[str]` (or `set()` on `OSError`).
  - `list_history_files(history_dir: Path | str = DEFAULT_HISTORY_DIR) -> list[Path]`:
    - If `Path(history_dir).is_dir()`, returns `sorted(Path(history_dir).glob("*.txt"))`; otherwise returns `[]`.
  - `resolve_history_choice(choice: str, files: list[Path], history_dir: Path | str = DEFAULT_HISTORY_DIR) -> Path | None`:
    - Strips `choice`. If empty, return `None`.
    - If `choice.isdigit()`: convert to 1-based index and return `files[idx - 1]` if `1 <= idx <= len(files)`, else `None`.
    - Otherwise check for an exact filename match (`candidate.name == cleaned`) in `files`, or check `(Path(history_dir) / cleaned)` and `Path(cleaned)` if `.is_file()`, returning `None` if not found.
  - `count_user_words(session: ChatSession, stopwords: set[str] | None = None) -> Counter[str]`:
    - Initialize `counts: Counter[str] = Counter()`.
    - Loop over `(speaker, text)` in `session.turns`:
      - Skip turns where `speaker != "user"`.
      - Tokenize `text` with `clean_words(text)`.
      - For each `word`, if `word not in ignored` (where `ignored = stopwords if stopwords is not None else set()`), increment `counts[word] += 1`.
    - Return `counts`.
  - `top_words(counts: Counter[str], limit: int = TOP_WORD_LIMIT) -> list[tuple[str, int]]`:
    - Sort `counts.items()` by `(-item[1], item[0])` for deterministic descending-count, alphabetical tie-breaking order and return `ordered[:limit]`.
  - `analyse_transcript(path: Path | str, stopwords_path: Path | str = DEFAULT_STOPWORDS_PATH, ignore_stopwords: bool = True) -> list[tuple[str, int]]`:
    - Load `session = ChatSession().load(path)`.
    - Load `stopwords = load_stopwords(stopwords_path) if ignore_stopwords else set()`.
    - Return `top_words(count_user_words(session, stopwords=stopwords), limit=TOP_WORD_LIMIT)`.
  - `run_analyser(history_dir: Path | str = DEFAULT_HISTORY_DIR, stopwords_path: Path | str = DEFAULT_STOPWORDS_PATH, target: str = "", ignore_stopwords: bool | None = None) -> None`:
    - Find `files = list_history_files(history_dir)`. If empty, print `"No saved transcripts found."` and return.
    - If `target` is non-empty, resolve via `resolve_history_choice(target, files, history_dir)`; else print numbered `Saved transcripts:` list and prompt `input("Choose a transcript by number or filename: ")` (catching `(EOFError, KeyboardInterrupt)`).
    - If resolution fails, print `"Invalid transcript selection."` and return.
    - If `ignore_stopwords is None`, prompt `input("Ignore stopwords? (y/n) [y]: ")` (catching `(EOFError, KeyboardInterrupt)`), setting `ignore_stopwords = not answer.startswith("n")`.
    - Compute `results = analyse_transcript(chosen, stopwords_path=stopwords_path, ignore_stopwords=ignore_stopwords)`.
    - Print `"No matching user words found in <filename>."` if empty, otherwise print `Top 10 user words in <filename> (stopwords ignored):` (or `(all words):`) followed by `1. <word>: <count>` lines.

## CLI Integration (`src/main.py`)
- Extend `parse_args(argv=None)`:
  - `--analyse`: `nargs="?"`, `const=""`, `default=None` (triggers `run_analyser(target=cli_args.analyse, ignore_stopwords=False if cli_args.include_stopwords else None)`).
  - `--include-stopwords`: `action="store_true"` (keeps stopwords when analysing).
- Calling `python3 src/main.py` without `--analyse` runs `run_chat()` as before.

## Viva Preparation ("Why" Question)
Be ready to explain from `src/session.py` and `src/analyser.py`:
- **What made it easy:** Feature 3's one-turn-per-line `speaker: text` format makes filtering `speaker == "user"` straightforward via `ChatSession.load()` or `line.startswith("user: ")` without parsing multi-line blocks.
- **What made it hard / what to change in Feature 3:** Plain `speaker: text` lines have no escaping or structured fields, so Feature 3 had to collapse newlines in messages (`" ".join(text.splitlines())`) and cannot store extra metadata (timestamps, session ID, mood score). Storing transcripts as JSON Lines (`.jsonl`) or structured JSON in Feature 3 would preserve newlines and metadata cleanly and make parsing unambiguous.

## Testing Plan
- All tests in `tests/test_history_analyser.py` create sample transcripts inside `tempfile.TemporaryDirectory` (using real wording from `src/responder.py` in sample bot turns) and never read or modify files in `history/`.
