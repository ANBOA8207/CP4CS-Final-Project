# Feature 2: Markov Text Generator — Plan

## Architecture & Files
- `data/alice.txt` — Public-domain training corpus (*Alice's Adventures in Wonderland*, Project Gutenberg #11, header/footer stripped).
- `data/SOURCES.md` — Attribution record (title, author, source URL, public-domain note).
- `src/markov.py` — Corpus loading, text normalization, word counting, successor map construction, and `MarkovGenerator` reply generation.
- `src/responder.py` — Keep `find_reply(message, fallback_fn=None)` backward-compatible for Feature 1 tests while allowing an optional fallback callable when no rule matches.
- `src/main.py` — Load the Markov model at startup and pass its reply generator as the fallback to `find_reply()`.
- `tests/test_markov_generator.py` — `unittest` suite testing cleaning, word counting, successor map construction, seeded determinism, user-bigram starting, 15-word length, early stop, and rule-first routing.

Only Python Standard Library modules (`pathlib`, `random`, `string`, `re`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## Text Normalization (`src/markov.py`)
- Define `STRIP_PUNCTUATION = string.punctuation + "“”‘’—–…"`.
- Implement `clean_words(text: str) -> list[str]`:
  1. Split `text` on whitespace (`text.split()`).
  2. Lowercase each token and `.strip(STRIP_PUNCTUATION)` from both ends.
  3. Keep only non-empty tokens.

---

## STUDENT WRITES: Word Counting (`src/markov.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Function:** `count_words(words: list[str]) -> dict[str, int]`
- **Data structure choice:** A Python `dict[str, int]` mapping each cleaned word to its frequency count.
- **Planned algorithm:**
  1. Initialize `counts: dict[str, int] = {}`.
  2. Loop through each `word` in `words`.
  3. Increment `counts[word] = counts.get(word, 0) + 1`.
  4. Return `counts`.

---

## STUDENT WRITES: Successor Map Construction (`src/markov.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Function:** `build_successor_map(words: list[str]) -> dict[tuple[str, str], list[str]]`
- **Data structure choice:** A Python `dict[tuple[str, str], list[str]]` mapping each 2-word bigram tuple `(words[i], words[i + 1])` to a `list` of following words `words[i + 2]`.
- **Why tuples for keys and lists for values:**
  - Keys must be `tuple` (immutable and hashable) because Python `dict` keys cannot be mutable `list` objects.
  - Values are `list`s retaining duplicates so that a word appearing multiple times after a bigram is proportionally more likely to be selected by `rng.choice(...)`.
- **Planned algorithm:**
  1. Initialize `successors: dict[tuple[str, str], list[str]] = {}`.
  2. If `len(words) < 3`, return `successors` (at least three words are needed to form one bigram plus one successor).
  3. Loop `i` from `0` to `len(words) - 3`:
     - Form `key = (words[i], words[i + 1])`.
     - Form `next_word = words[i + 2]`.
     - Append `next_word` to `successors.setdefault(key, [])`.
  4. Return `successors`.

---

## Reply Generation (`src/markov.py`)
- Named constants: `REPLY_WORD_COUNT = 15` and `DEFAULT_CORPUS_PATH = Path("data/alice.txt")`.
- Class `MarkovGenerator`:
  - `__init__(self, text: str = "", seed: int | None = None)`:
    - Tokenizes `text` via `clean_words(text)`.
    - Computes `self.word_counts = count_words(self.words)`.
    - Computes `self.successor_map = build_successor_map(self.words)`.
    - Stores `self._rng = random.Random(seed)` so seeded runs are isolated and repeatable.
  - `@classmethod from_file(cls, path: Path = DEFAULT_CORPUS_PATH, seed: int | None = None)`:
    - Reads UTF-8 text from `path` if it exists; returns an empty `MarkovGenerator` if missing/unreadable.
  - `_choose_start_bigram(self, message: str, rng: random.Random) -> tuple[str, str] | None`:
    - If `not self.successor_map`, return `None`.
    - Clean `message` with `clean_words(message)`.
    - Check consecutive pairs `(user_words[i], user_words[i + 1])` in order; return the first pair present in `self.successor_map`.
    - If none match, pick `rng.choice(list(self.successor_map.keys()))` using the passed-in `rng` so `generate_reply(..., seed=...)` is fully deterministic from start bigram through final word.
  - `generate_reply(self, message: str = "", word_count: int = REPLY_WORD_COUNT, seed: int | None = None) -> str | None`:
    - If `word_count <= 0` or `not self.successor_map`, return `None`.
    - Choose RNG: `rng = random.Random(seed) if seed is not None else self._rng`.
    - Pick `start = self._choose_start_bigram(message, rng)`.
    - Initialize `result = list(start)[:word_count]`.
    - While `len(result) < word_count`:
      - `key = (result[-2], result[-1])`
      - `choices = self.successor_map.get(key)`
      - If `not choices`: `break` (early stop only when no successors exist).
      - `result.append(rng.choice(choices))`
    - Return `" ".join(result)`.

## Integration with `src/responder.py` and `src/main.py`
- Update `find_reply(message: str, fallback_fn: Callable[[str], str | None] | None = None) -> str` in `src/responder.py`:
  - Empty input still returns `EMPTY_REPLY`.
  - Matching rules still return immediately.
  - If no rule matches and `fallback_fn` is provided, call `fallback_reply = fallback_fn(message)`; return `fallback_reply` if non-empty, otherwise `FALLBACK_REPLY`.
- In `src/main.py`, load `generator = MarkovGenerator.from_file()` once at startup and pass `fallback_fn=generator.generate_reply` into `find_reply()`.

## Viva Preparation ("Why" Questions)
Be ready to explain from `src/markov.py`:
- Why bigram keys must be tuples rather than lists (hashability/immutability requirement for `dict` keys).
- What duplicate entries in a successor list represent (empirical frequency weighting during random selection).

## Testing Plan
- Unit tests in `tests/test_markov_generator.py` verifying word cleaning, `count_words()`, `build_successor_map()`, seeded repeatability (including random start bigram selection), 15-word output length, early stop on dead-end bigrams, user-bigram start priority, missing-corpus safety, and rule-first fallback integration.
- Manual CLI session checking `data/alice.txt` bigram count and interactive replies.
