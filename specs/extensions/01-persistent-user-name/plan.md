# Extension 1: Persistent User Name and Session Mood — Plan

## Architecture & Files
- `src/user_profile.py` — Named `user_profile` (not `profile`, which clashes with Python's standard library `profile` module). Defines `DEFAULT_PROFILE_PATH = Path("data/user_profile.json")`, `VALID_MOODS = ("positive", "negative", "neutral")`, `UserProfile` dataclass, `load_profile()`, `save_profile()`, `normalize_name()`, `extract_startup_name()`, and `compute_session_mood()`, using `try ... except ModuleNotFoundError` imports matching the rest of `src/`.
- `src/main.py` — Updates `run_chat(..., profile_path: Path | str | None = DEFAULT_PROFILE_PATH)` to load the profile on startup, greet returning users (with saved name and `last_mood`) or prompt new users for their name, persist name updates, and save `last_mood` on `bye`/`goodbye` exit.
- `.gitignore` — Ignores runtime `data/user_profile.json` so personal local state is not committed by mistake.
- `tests/test_persistent_user_name.py` — `unittest` suite testing profile load/save, corrupt/missing file recovery, bare/`I'm`/`my name is` name extraction, capitalization, stopword/mood-word rejection (`"ok"`, `"yes"`, `"tired"`), rule-first priority at the startup prompt, session mood aggregation, and multi-session persistence using `tempfile.TemporaryDirectory` only.
- Existing `tests/test_rule_responder.py`, `tests/test_markov_generator.py`, `tests/test_conversation_memory.py`, `tests/test_trigram_model.py`, `tests/test_spell_checker.py`, and `tests/test_mood_replies.py` — Pass `profile_path=None` in their `run_chat()` test calls so pre-extension tests stay isolated from `data/user_profile.json`.

Only Python Standard Library modules (`dataclasses`, `json`, `pathlib`, `re`, `unittest`) plus existing `load_stopwords` (`src/analyser.py`), `POSITIVE_WORDS`/`NEGATIVE_WORDS`/`score_mood`/`classify_mood` (`src/mood.py`), and `extract_user_name` (`src/session.py`) are used, per `specs/constitution/tech-stack.md`.

---

## Why This Storage Format (and What Could Break)

### Why JSON (`data/user_profile.json`)
- **Standard-library native:** Python's built-in `json` module parses and serializes structured key-value data directly with zero third-party dependencies.
- **Self-describing & readable:** Storing `{"user_name": ..., "last_mood": ...}` makes field names explicit and human-inspectable, unlike an unlabelled plain-text line format.
- **Extensible:** Additional preference keys (such as preferred model order) can be added later without breaking existing keys.

### What Could Break
- **Corrupt or hand-edited files:** Manual edits or an interrupted write could leave invalid JSON syntax, a non-dictionary root (e.g. `[]`), or wrong types/mood strings. `load_profile()` guards against `(OSError, UnicodeDecodeError, json.JSONDecodeError)` and validates `user_name` (non-empty `str`) and `last_mood in VALID_MOODS`, falling back to `None` cleanly.
- **Single-user file:** One shared `data/user_profile.json` assumes one user per workspace; a second person using the same folder will be greeted with the prior user's name until they say `"my name is <NewName>"`.
- **Bare-word ambiguity at startup:** Excluding `RULES`, `data/stopwords.txt`, `POSITIVE_WORDS`, and `NEGATIVE_WORDS` prevents common conversational replies like `"ok"`, `"yes"`, `"hello"`, or `"tired"` from being stored as names. However, any other single alphabetic word (such as an uncommon noun or typo) would still be treated as a bare name at the startup prompt, while real names that happen to be stopwords or mood words (such as `"Joy"` or `"May"`) require `"my name is Joy"` instead of a bare word.
- **Word-by-word mood carryover:** Because Feature 6 scoring ignores negation (e.g. `"I am not happy"` scores positive), an inaccurate turn score carries into `last_mood` on the next startup.

---

## Module Design (`src/user_profile.py`)
- **Constants & Dataclass:**
  - `DEFAULT_PROFILE_PATH = Path("data/user_profile.json")`
  - `VALID_MOODS = ("positive", "negative", "neutral")`
  - `@dataclass class UserProfile`: `user_name: str | None = None`, `last_mood: str | None = None`
- **Functions:**
  - `load_profile(path: Path | str = DEFAULT_PROFILE_PATH) -> UserProfile`:
    - Reads `Path(path)` as UTF-8 and parses with `json.loads()`.
    - On any `(OSError, UnicodeDecodeError, json.JSONDecodeError)` or if the parsed value is not a `dict`, returns `UserProfile()`.
    - Validates `user_name` (`raw_name.strip()` if `isinstance(raw_name, str)` and non-empty, else `None`) and `last_mood` (`raw_mood if raw_mood in VALID_MOODS else None`).
  - `save_profile(profile: UserProfile, path: Path | str = DEFAULT_PROFILE_PATH) -> Path`:
    - Ensures parent directory exists (`mkdir(parents=True, exist_ok=True)`), writes formatted JSON (`indent=2`) with `encoding="utf-8"`, and returns `Path(path)`.
  - `normalize_name(name: str) -> str`:
    - Capitalizes the name (preserving hyphenated parts via `"-".join(part.capitalize() for part in name.strip().split("-"))`, e.g. `"angel"` -> `"Angel"`).
  - `extract_startup_name(message: str, stopwords: set[str] | None = None, positive_words: Mapping[str, int] = POSITIVE_WORDS, negative_words: Mapping[str, int] = NEGATIVE_WORDS) -> str | None`:
    - First checks `extract_user_name(message)` (handles `"my name is Ada"` -> `"Ada"`).
    - Next checks `r"(?:i['’]?m|im|i am)\s+([A-Za-z][A-Za-z'-]*)[!.]*"` (fullmatch, case-insensitive, handles `"I'm angel"` -> `"Angel"`, rejecting if the word is in `stopwords`, `positive_words`, or `negative_words`).
    - Next checks bare single name `r"([A-Za-z][A-Za-z'-]*)[!.]*"` (fullmatch), rejecting if lowercased word is in `stopwords`, `positive_words`, or `negative_words`.
    - Returns normalized (capitalized) name or `None`.
  - `compute_session_mood(session: ChatSession) -> str`:
    - Computes `total = sum(score_mood(text) for speaker, text in session.turns if speaker == "user")` and returns `classify_mood(total)`.

## Startup & Exit Integration (`src/main.py`)
- `run_chat(..., profile_path: Path | str | None = DEFAULT_PROFILE_PATH)`:
  - When `profile_path is not None`:
    - Load `profile = load_profile(profile_path)` and `stopwords = load_stopwords()`.
    - Set `session.user_name = profile.user_name`.
    - Print startup greeting:
      - If `profile.user_name` and `profile.last_mood`: `Bot: Welcome back, <name>! Last time we chatted, your mood seemed <last_mood>.`
      - Else if `profile.user_name`: `Bot: Welcome back, <name>!`
      - Else if `profile.last_mood`: `Bot: Last time we chatted, your mood seemed <last_mood>.` followed by `Bot: Hi! What is your name?`
      - Else: `Bot: Hi! What is your name?`
    - Track `awaiting_name = profile.user_name is None` for the first user turn only:
      - Reset `awaiting_name = False` after reading the first line.
      - Check `extract_user_name(user_input)` (explicit `"my name is ..."`) first, then check `is_exit_command` and `RULES` (rules come first!).
      - If no rule matched, call `extract_startup_name(user_input, stopwords=stopwords)`; if a name is returned, set `session.user_name` and `profile.user_name`, call `save_profile(profile, profile_path)`, and reply `f"Nice to meet you, {name}."`.
      - Otherwise run `find_reply(...)` normally.
    - Whenever `session.user_name` changes mid-session (e.g. `"my name is Grace"`), normalize and save `profile.user_name` to `profile_path`.
    - On `is_exit_command(user_input)`: after saving the transcript to `history_dir`, set `profile.last_mood = compute_session_mood(session)` and `save_profile(profile, profile_path)`.

## Testing Plan
- Unit tests in `tests/test_persistent_user_name.py` covering all validation scenarios below using `tempfile.TemporaryDirectory` for both `profile_path` and `history_dir`.
- Measure the saved JSON profile byte size and run the two-session verification script from the repository root, recording the real measured output in `validation.md`.
