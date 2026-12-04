# Feature 6: Mood-Based Reply Selection — Plan

## Architecture & Files
- `src/mood.py` — Defines `POSITIVE_WORDS`, `NEGATIVE_WORDS`, `MOOD_REPLIES`, `score_mood()`, `classify_mood()`, and `MoodResponder`.
- `src/main.py` — Loads `MoodResponder()` in `run_chat()` and builds the fallback callable so unmatched messages combine the mood-selected reply with the Markov generator reply.
- `tests/test_mood_replies.py` — `unittest` suite testing disjoint word lists, scoring (positive, negative, neutral, and mixed messages), tone selection, seeded repeatability, rule-first priority, and `run_chat()` CLI integration with a temporary `history_dir`.

Only Python Standard Library modules (`random`, `unittest`) plus existing `clean_words()` in `src/markov.py` are used, per `specs/constitution/tech-stack.md`.

## `STUDENT WRITES` Status
- Feature 6 introduces no new `STUDENT WRITES` sections in `ASSIGNMENT.md`.

---

## Word Lists & Scoring Design (`src/mood.py`)
- **Word dictionaries (`dict[str, int]`):**
  - `POSITIVE_WORDS`: 24 upbeat words mapped to `1`:
    `happy`, `great`, `good`, `wonderful`, `awesome`, `excellent`, `fantastic`, `glad`, `joy`, `joyful`, `excited`, `amazing`, `love`, `loved`, `nice`, `fun`, `cheerful`, `bright`, `calm`, `hopeful`, `proud`, `smile`, `pleased`, `brilliant`.
  - `NEGATIVE_WORDS`: 24 negative/distress words mapped to `1`:
    `sad`, `bad`, `terrible`, `awful`, `horrible`, `upset`, `angry`, `mad`, `worried`, `stressed`, `anxious`, `tired`, `lonely`, `hurt`, `hate`, `hated`, `hard`, `tough`, `frustrated`, `disappointed`, `unhappy`, `gloomy`, `nervous`, `afraid`.
  - Note: Words already caught by Feature 1 rules (like `sorry`) are excluded, and `POSITIVE_WORDS` and `NEGATIVE_WORDS` share zero keys.
- **Reply pools (`dict[str, list[str]]`):**
  - `MOOD_REPLIES["positive"]`:
    - `"That sounds wonderful! I'm glad things are going well."`
    - `"Love the positive energy! Keep enjoying your day."`
    - `"Awesome to hear that—you sound upbeat today!"`
  - `MOOD_REPLIES["negative"]`:
    - `"I'm sorry things feel heavy right now. Take a breath and go one step at a time."`
    - `"That sounds tough. Be gentle with yourself today."`
    - `"I hear you—rough moments pass, and it's okay to slow down."`
  - `MOOD_REPLIES["neutral"]`:
    - `"I hear you. Tell me a bit more about what's on your mind."`
    - `"Thanks for sharing that. What would you like to talk about next?"`
    - `"Got it. Feel free to keep chatting or ask me anything."`
- **Functions & `MoodResponder`:**
  - `score_mood(message: str, positive_words=POSITIVE_WORDS, negative_words=NEGATIVE_WORDS) -> int`:
    - Tokenize `message` via `clean_words(message)`.
    - Start `score = 0`; for each token, add `1` if in `positive_words`, subtract `1` if in `negative_words`.
    - Return `score`.
  - `classify_mood(score: int) -> str`:
    - Return `"positive"` if `score > 0`, `"negative"` if `score < 0`, else `"neutral"`.
  - **Mixed positive + negative behaviour:**
    - Both lists are checked across all cleaned tokens and combined by net score (`positive_count - negative_count`). A message with more positive than negative words scores `> 0` (`"positive"`), more negative than positive scores `< 0` (`"negative"`), and equal counts cancel out to `0` (`"neutral"`).
  - `class MoodResponder`:
    - `__init__(self, positive_words=POSITIVE_WORDS, negative_words=NEGATIVE_WORDS, reply_pools=MOOD_REPLIES, seed: int | None = None)`
    - `score_message(self, message: str) -> int`
    - `get_tone(self, message: str) -> str`
    - `choose_reply(self, message: str, seed: int | None = None) -> str`: uses `rng = random.Random(seed) if seed is not None else self._rng` to return `rng.choice(self.reply_pools[tone])`.

## Known Limitations
- Scoring is word-by-word and ignores negation (for example, `"I am not happy"` scores positive because `"happy"` is matched without considering `"not"`) and broader sentence context. This simple dictionary-scoring behaviour is intentional for Feature 6.

## Chat Loop Integration (`src/main.py`)
- Define a small fallback helper in `src/main.py`:
  - `mood_reply = mood_responder.choose_reply(message)`
  - `markov_reply = generator.generate_reply(message)`
  - Return `f"{mood_reply} {markov_reply}"` if `markov_reply` else `mood_reply`.
- Pass this fallback callable to `find_reply(user_input, fallback_fn=..., user_name=session.user_name)`, keeping rule priority, spell checking, session memory, and `bye`/`goodbye` auto-saving intact.

## Viva Preparation ("Why" Questions)
Be ready to explain from `src/mood.py`:
- Why storing word lists as dictionary keys gives fast O(1) average-time hash lookup (and optionally allows attaching weights or scores to each key).
- What breaks if a word appears in both `POSITIVE_WORDS` and `NEGATIVE_WORDS`: each occurrence adds `+1` and `-1` (cancelling itself to `0`), or if merged into one score dictionary, one sentiment silently overwrites the other.

## Testing Plan
- Unit tests in `tests/test_mood_replies.py` covering all validation cases below, using `tempfile.TemporaryDirectory` for `run_chat()` so `history/` stays clean.
