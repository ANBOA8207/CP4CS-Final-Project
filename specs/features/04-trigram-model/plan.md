# Feature 4: Trigram Model — Plan

## Architecture & Files
- `src/markov.py` — Keep `build_successor_map()` (bigram) and add `build_trigram_map()`, add `DEFAULT_MODEL_TYPE = "trigram"` and `VALID_MODEL_TYPES = ("bigram", "trigram")`, and update `MarkovGenerator` to support both modes plus per-step trigram-to-bigram fallback.
- `src/main.py` — Accept optional `model_type` in `run_chat()`, support an optional `--model {bigram,trigram}` CLI argument via `argparse`, and print the bigram and trigram key counts at startup.
- `tests/test_trigram_model.py` — `unittest` suite testing trigram map construction, bigram vs. trigram mode switching, per-step trigram-to-bigram fallback, user-trigram start priority, seeded determinism in trigram mode, startup key-count output, and `data/alice.txt` model size comparison.

Only Python Standard Library modules (`argparse`, `pathlib`, `random`, `string`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

## `STUDENT WRITES` Status
- Feature 4 introduces no new `STUDENT WRITES` sections in `ASSIGNMENT.md`.
- The Feature 2 `STUDENT WRITES` bigram function `build_successor_map(words)` remains in `src/markov.py` and continues to construct the bigram map (`tuple[str, str] -> list[str]`).

---

## Trigram Map & Model Selection Design (`src/markov.py`)
- **Constants:**
  - `VALID_MODEL_TYPES = ("bigram", "trigram")`
  - `DEFAULT_MODEL_TYPE = "trigram"`
- **Map builder:**
  - Add `build_trigram_map(words: list[str]) -> dict[tuple[str, str, str], list[str]]`:
    1. Initialize `successors: dict[tuple[str, str, str], list[str]] = {}`.
    2. If `len(words) < 4`, return `successors` (at least 4 words are needed for one trigram plus one successor).
    3. For `i` in `range(len(words) - 3)`:
       - `key = (words[i], words[i + 1], words[i + 2])`
       - `successors.setdefault(key, []).append(words[i + 3])`
    4. Return `successors`.
- **Class `MarkovGenerator` updates:**
  - `__init__(self, text: str = "", seed: int | None = None, model_type: str = DEFAULT_MODEL_TYPE)`:
    - Validate `model_type in VALID_MODEL_TYPES` (raise `ValueError` otherwise).
    - Compute `self.words`, `self.word_counts`, `self.successor_map = build_successor_map(self.words)`, `self.trigram_map = build_trigram_map(self.words)`, `self.model_type = model_type`, and `self._rng = random.Random(seed)`.
  - `from_file(cls, path=DEFAULT_CORPUS_PATH, seed=None, model_type=DEFAULT_MODEL_TYPE)`:
    - Pass `model_type` through to `cls(...)`.
  - `_choose_start_trigram(self, message: str, rng: random.Random) -> tuple[str, ...] | None`:
    - If `self.trigram_map` is empty, fall back to `self._choose_start_bigram(message, rng)`.
    - Clean `message` with `clean_words(message)` and scan consecutive 3-word tuples `(user_words[i], user_words[i + 1], user_words[i + 2])`; return the first match found in `self.trigram_map`.
    - Otherwise return `rng.choice(list(self.trigram_map.keys()))`.
  - `generate_reply(self, message: str = "", word_count: int = REPLY_WORD_COUNT, seed: int | None = None, model_type: str | None = None) -> str | None`:
    - Resolve `active_model = model_type or self.model_type` and validate `active_model in VALID_MODEL_TYPES`.
    - If `word_count <= 0` or (`not self.successor_map` and `not self.trigram_map`), return `None`.
    - Choose `rng = random.Random(seed) if seed is not None else self._rng`.
    - If `active_model == "bigram"`: keep existing Feature 2 bigram loop using `self.successor_map`.
    - If `active_model == "trigram"`:
      1. Pick `start = self._choose_start_trigram(message, rng)`. If `None`, return `None`.
      2. Initialize `result = list(start)[:word_count]`.
      3. While `len(result) < word_count`:
         - Try trigram lookup first when `len(result) >= 3`:
           `choices = self.trigram_map.get((result[-3], result[-2], result[-1]))`
         - If `not choices`, fall back to bigram lookup for this step:
           `choices = self.successor_map.get((result[-2], result[-1]))`
         - If still `not choices`, `break`.
         - `result.append(rng.choice(choices))`
      4. Return `" ".join(result)`.

## Startup Comparison & CLI Setting (`src/main.py`)
- Update `run_chat(history_dir: Path | str = DEFAULT_HISTORY_DIR, model_type: str = DEFAULT_MODEL_TYPE) -> None`:
  - Load `generator = MarkovGenerator.from_file(model_type=model_type)`.
  - Print the startup banner and model comparison line:
    `print(f"Model keys - bigram: {len(generator.successor_map)}, trigram: {len(generator.trigram_map)} (active: {generator.model_type})")`
- Add `parse_args(argv=None)` using `argparse` with `--model` (`choices=VALID_MODEL_TYPES`, `default=DEFAULT_MODEL_TYPE`) and pass `args.model` to `run_chat()`.

## Viva Preparation ("Why" Question)
Measured on `data/alice.txt` (26,465 words): **14,735** bigram keys vs. **22,936** trigram keys. Be ready to explain:
- Why a longer key (`3` words instead of `2`) creates more distinct keys (using more memory) and shorter successor lists per key.
- What trigram keys gain (stronger local grammar and coherence), and that the bigram fallback happens only when a trigram key has zero successors, which in a real corpus happens only at the end of the text.

## Testing Plan
- Unit tests in `tests/test_trigram_model.py` covering all validation cases below using deterministic seeds and `tempfile.TemporaryDirectory`.
- Confirm all existing Feature 1–3 tests remain green (`python3 -m unittest discover -s tests -v`).
