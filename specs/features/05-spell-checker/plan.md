# Feature 5: Spell Checker — Plan

## Architecture & Files
- `data/words.txt` — Freely licensed English word list (`dwyl/english-words` `words_alpha.txt`, The Unlicense, 370,105 words), one word per line.
- `data/SOURCES.md` — Attribution record for `data/words.txt`.
- `src/spellcheck.py` — Implements `DEFAULT_WORDS_PATH = Path("data/words.txt")`, the `STUDENT WRITES` functions `load_word_list()` and `is_known_word()`, `SpellChecker`, and `format_suggestions()`.
- `src/main.py` — Loads `SpellChecker.from_file()` at startup in `run_chat()` and prints spelling suggestions (when any unknown words have close matches) before `Bot: <reply>`.
- `tests/test_spell_checker.py` — `unittest` suite testing `load_word_list()`, `is_known_word()`, length-indexed `difflib` suggestions (`cutoff=0.6`), punctuation/numeric filtering, deduplication, missing-file safety, `data/words.txt` lookup, and `run_chat()` CLI integration using temporary `history_dir` folders.

Only Python Standard Library modules (`difflib`, `pathlib`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## STUDENT WRITES: Loading the Word List (`src/spellcheck.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Function:** `load_word_list(path: Path | str = DEFAULT_WORDS_PATH) -> set[str]`
- **Data structure choice:** A Python `set[str]` containing normalized lowercase words.
- **Planned algorithm:**
  1. Convert `path` to `Path(path)` and initialize `words: set[str] = set()`.
  2. Read the file line by line in UTF-8; if an `OSError` occurs (e.g. missing file), return the empty `set`.
  3. For each line, strip whitespace and lowercase (`word = line.strip().lower()`).
  4. If `word` is non-empty, add it to `words`.
  5. Return `words`.

---

## STUDENT WRITES: Membership Check (`src/spellcheck.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Function:** `is_known_word(word: str, known_words: set[str]) -> bool`
- **Planned algorithm:**
  1. Guard against non-string or empty input: if `not isinstance(word, str)`, return `False`.
  2. Normalize with `cleaned = word.strip().lower()`.
  3. Return `bool(cleaned) and cleaned in known_words` using O(1) average-time `set` membership lookup.

---

## Distance Function & `SpellChecker` Design (`src/spellcheck.py`)
- **Chosen distance / similarity method (`difflib` + length index):**
  - Uses `difflib.get_close_matches(word, candidates, n=1, cutoff=0.6)` from the Python standard library.
  - **Why `difflib` with a length index:** `difflib.SequenceMatcher` computes Ratcliff/Obershelp character-sequence similarity (`2 * M / T`) without external libraries. To keep suggestions fast across a 370,105-word dictionary, `SpellChecker` builds a length index `self._words_by_length: dict[int, list[str]]` once at startup (from `sorted(self.known_words)` for deterministic tie-breaking). When `suggest_word()` runs, it only compares against dictionary words whose length is within `2` of the typo's length (`abs(len(candidate) - len(word)) <= 2`), and enforces `cutoff=0.6` with no `cutoff=0.0` fallback.
- **Class `SpellChecker`:**
  - `__init__(self, known_words: set[str] | None = None)`:
    - Stores `self.known_words: set[str] = known_words if known_words is not None else set()`.
    - Builds `self._words_by_length: dict[int, list[str]]` once by iterating over `sorted(self.known_words)` and grouping each word under `len(word)`.
  - `@classmethod from_file(cls, path: Path | str = DEFAULT_WORDS_PATH) -> "SpellChecker"`:
    - Calls `load_word_list(path)` and returns `cls(words)`.
  - `suggest_word(self, word: str) -> str | None`:
    - If `not self.known_words` or `not isinstance(word, str)` or `not word.strip()`: return `None`.
    - Normalize `target = word.strip().lower()`.
    - Collect `candidates` from `self._words_by_length.get(length, [])` for `length` in `range(max(1, len(target) - 2), len(target) + 3)`.
    - If `not candidates`: return `None`.
    - Call `matches = difflib.get_close_matches(target, candidates, n=1, cutoff=0.6)`.
    - Return `matches[0]` if `matches`, else `None`.
  - `check_message(self, message: str) -> list[tuple[str, str]]`:
    - Tokenize `message` with `clean_words(message)` from `src/markov.py`.
    - Track `seen: set[str] = set()` and `suggestions: list[tuple[str, str]] = []`.
    - For each `word` in tokens:
      - Skip if `not word.isalpha()` or `word in seen`.
      - Add `word` to `seen`.
      - If `not is_known_word(word, self.known_words)`:
        - `suggestion = self.suggest_word(word)`
        - If `suggestion is not None`: `suggestions.append((word, suggestion))`.
    - Return `suggestions`.
- **Helper `format_suggestions(suggestions: list[tuple[str, str]]) -> str | None`:**
  - If `not suggestions`: return `None`.
  - Format pairs as `f"'{word}' -> '{suggestion}'"`.
  - Prefix `"Spelling suggestion: "` for 1 item, or `"Spelling suggestions: "` for 2+ items.

## Chat Loop Integration (`src/main.py`)
- Update `run_chat(...)`:
  - Load `spell_checker = SpellChecker.from_file()` at startup alongside `MarkovGenerator.from_file()`.
  - After reading `user_input`:
    - `suggestion_line = format_suggestions(spell_checker.check_message(user_input))`
    - If `suggestion_line`: `print(suggestion_line)`
    - Continue computing and printing `Bot: <reply>` and recording `(user, user_input)` and `(bot, reply)` in `ChatSession`.

## Viva Preparation ("Why" Question)
Be ready to explain from `src/spellcheck.py`:
- Why `word in known_words` on a `set` is much faster than scanning a `list` (hash table lookup vs. sequential element-by-element comparison).
- For a word list of 100,000 words and a missing word: scanning a `list` makes **100,000** comparisons (every item must be checked before concluding the word is absent), whereas a `set` hashes the word once and inspects roughly **1** (a tiny constant number of) slot(s) in the hash table.

## Testing Plan
- Unit tests in `tests/test_spell_checker.py` covering controlled word sets, `data/words.txt`, length-within-2 pruning, `cutoff=0.6` no-match behaviour, edge cases (punctuation, numbers, duplicates, missing file), and `run_chat()` integration (using temporary `history_dir` so `history/` stays clean).
