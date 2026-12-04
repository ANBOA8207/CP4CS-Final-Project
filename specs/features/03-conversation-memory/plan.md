# Feature 3: Conversation Memory and Saved History — Plan

## Architecture & Files
- `src/session.py` — Defines `DEFAULT_HISTORY_DIR = Path("history")`, `build_history_path()`, `extract_user_name()`, and the `ChatSession` class including the `STUDENT WRITES` `save()` and `load()` methods.
- `src/responder.py` — Adds a name-recall rule (`what is my name` / `do you know my name` / `who am i`), adds optional `user_name: str | None = None` to `find_reply()`, and personalizes greeting, thanks, farewell, and name-recall replies when `user_name` is provided.
- `src/main.py` — Creates a `ChatSession` in `run_chat()`, extracts/updates `session.user_name` on each user message, passes `user_name=session.user_name` into `find_reply()`, records each `(user, reply)` pair in `session`, and auto-saves to `history/session-YYYY-MM-DD-HHMM.txt` when `is_exit_command(user_input)` is `True`.
- `tests/test_conversation_memory.py` — `unittest` suite testing turn recording, `save()`/`load()` round-trips, colons in messages, in-session name memory, personalized rule replies, and timestamped auto-save on `bye`/`goodbye`.

Only Python Standard Library modules (`datetime`, `pathlib`, `re`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## `ChatSession` Class Design (`src/session.py`)
- **Attributes:**
  - `self.turns: list[tuple[str, str]] = []`
  - `self.user_name: str | None = None`
- **Helpers:**
  - `extract_user_name(message: str) -> str | None`: searches for `r"\bmy name is ([A-Za-z][A-Za-z'-]*)"` (case-insensitive) and returns the captured name or `None`.
  - `add_turn(self, speaker: str, text: str) -> None`:
    1. Validate `speaker in ("user", "bot")`; raise `ValueError` otherwise.
    2. Normalize newlines in `text` (`" ".join(text.splitlines())` if newlines exist, preserving exact empty string `""` when `text == ""`).
    3. Append `(speaker, clean_text)` to `self.turns`.
    4. If `speaker == "user"`, check `extract_user_name(clean_text)` and update `self.user_name` when a name is found.
  - `build_history_path(history_dir: Path = DEFAULT_HISTORY_DIR, now: datetime | None = None) -> Path`:
    - Uses `now or datetime.now()` and returns `history_dir / now.strftime("session-%Y-%m-%d-%H%M.txt")`.

---

## STUDENT WRITES: Saving Transcripts (`src/session.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Method:** `save(self, path: Path | str) -> Path`
- **Planned algorithm:**
  1. Convert `path` to `target = Path(path)`.
  2. Ensure the parent folder exists via `target.parent.mkdir(parents=True, exist_ok=True)`.
  3. Open `target` in write mode with `encoding="utf-8"`.
  4. For each `(speaker, text)` in `self.turns`, write `f"{speaker}: {text}\n"`.
  5. Return `target`.

---

## STUDENT WRITES: Loading Transcripts (`src/session.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Method:** `load(self, path: Path | str) -> "ChatSession"`
- **Planned algorithm:**
  1. Convert `path` to `source = Path(path)`.
  2. Read lines from `source` with `encoding="utf-8"` (letting `FileNotFoundError` propagate if the file does not exist).
  3. Reset `self.turns = []` and `self.user_name = None`.
  4. For each line in the file:
     - Strip trailing `\r\n` (`line = raw_line.rstrip("\r\n")`).
     - Skip blank lines (`if not line.strip(): continue`).
     - If `": "` is not in `line`, skip the malformed line.
     - Split once on the first `": "`: `speaker, text = line.split(": ", 1)`.
     - If `speaker in ("user", "bot")`: call `self.add_turn(speaker, text)` so both the turn and any remembered `user_name` are restored.
  5. Return `self`.

---

## Rule Responder Personalization (`src/responder.py`)
- Add a name-recall rule to `RULES` (before the bot-identity rule):
  - `r"\b(what is my name|do you know my name|who am i)\b": "You haven't told me your name yet."`
- Update `find_reply(message: str, fallback_fn: Callable[[str], str | None] | None = None, user_name: str | None = None) -> str`:
  - Empty input still returns `EMPTY_REPLY` (`"Say something and I will reply."`).
  - If `user_name` is non-empty and the matched rule is:
    - Name recall: return `f"Your name is {user_name}."`
    - Greeting (`"Hello! How can I help you today?"`): return `f"Hello, {user_name}! How can I help you today?"`
    - Thanks (`"You're welcome!"`): return `f"You're welcome, {user_name}!"`
    - Farewell (`"Goodbye! Have a great day."`): return `f"Goodbye, {user_name}! Have a great day."`
  - All other matched rules (and calls where `user_name is None`) return the exact existing template wording, preserving backward compatibility with Features 1 and 2 tests.

## Chat Loop Integration (`src/main.py`)
- Update `run_chat(history_dir: Path = DEFAULT_HISTORY_DIR) -> None`:
  1. Instantiate `generator = MarkovGenerator.from_file()` and `session = ChatSession()`.
  2. On each turn:
     - Capture `user_input = input("You: ")` (exiting cleanly on `EOFError` / `KeyboardInterrupt`).
     - Compute `reply = find_reply(user_input, fallback_fn=generator.generate_reply, user_name=session.user_name)`.
     - Record both turns: `session.add_turn("user", user_input)` and `session.add_turn("bot", reply)` (updating `session.user_name` after generating the reply so `"my name is Ada"` still gets `"Nice to meet you, Ada."` on that turn and personalized replies on subsequent turns).
     - Print `f"Bot: {reply}"`.
     - If `is_exit_command(user_input)`:
       - `saved_path = session.save(build_history_path(history_dir))`
       - Print `f"Session saved to {saved_path}"` and `break`.
- Note on existing tests: update `tests/test_rule_responder.py` and `tests/test_markov_generator.py` calls to `run_chat(...)` to pass a temporary `history_dir` so automated test runs never leave scratch transcripts in `history/`.

## Viva Preparation ("Why" Questions)
Be ready to explain from `src/session.py`:
- Why the saved file stores one turn per line in `speaker: text` format.
- How this line-oriented format makes Feature 7 (`07-history-analyser`, counting words in `user` turns only) straightforward to parse with `startswith("user: ")` or `split(": ", 1)`—and where it gets harder if a user message contains newlines or if richer metadata (timestamps, mood scores) were needed later.

## Testing Plan
- Unit tests in `tests/test_conversation_memory.py` covering all validation cases below using `tempfile.TemporaryDirectory` for `save()`, `load()`, and `run_chat()` auto-saving.
