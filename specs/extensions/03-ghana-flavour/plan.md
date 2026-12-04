# Extension 3: Ghanaian Greetings and Phrases — Plan

## Architecture & Files
- `src/ghana_rules.py` — Defines `GHANA_RULES: dict[str, str]` (ordered regex pattern -> reply template), `GHANA_WORDS: set[str]` (containing only the listed Ghanaian words in both Unicode and ASCII forms), and `find_ghana_reply(message: str) -> str | None`. Includes a clearly marked empty `# STUDENT ADDS MORE EWE PHRASES HERE` block inside `GHANA_RULES` with a comment explaining how to add a phrase.
- `src/responder.py` — Imports `find_ghana_reply` and checks it **only after** `RULES` has no match and **before** `fallback_fn`, keeping `RULES` order and replies 100% untouched.
- `src/spellcheck.py` — Adds optional `extra_words: set[str] | None = None` to `SpellChecker.__init__()` and `SpellChecker.from_file()` (default `None` so existing `test_spell_checker.py` word counts remain `370,105`).
- `src/main.py` — Passes `extra_words=GHANA_WORDS` to `SpellChecker.from_file(extra_words=GHANA_WORDS)` in `run_chat()`.
- `tests/test_ghana_flavour.py` — `unittest` suite testing all Twi, Ewe, and Ghanaian chat rules in both Unicode and ASCII forms, uppercase `re.IGNORECASE` matching (`"ƐTE SƐN"`, `"WOEZƆ"`), `SpellChecker` handling of `ɛ`, `ɔ`, `ŋ`, `Akpe kaka` before `Akpe` priority, existing `RULES` precedence, zero spelling suggestions for Ghanaian phrases, and `run_chat()` integration using `tempfile.TemporaryDirectory`.

Only Python Standard Library modules (`re`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## Phrases the Student Must Double-Check
Please verify the spelling, diacritics, and cultural phrasing of these entries in `src/ghana_rules.py` before final submission:
1. **Twi:** `"Akwaaba"`, `"Maakye"`, `"Maaha"`, `"Maadwo"`, `"Ɛte sɛn?"` / `"Ete sen?"`, `"Me ho yɛ"`, `"Medaase"`, `"Yɛbɛhyia"`, `"Nante yie"`.
2. **Ewe:** `"Woezɔ"`, `"Akpe"`, `"Akpe kaka"`, plus any extra Ewe phrases you add in the `# STUDENT ADDS MORE EWE PHRASES HERE` section.
3. **Ghanaian chat words:** `"chale"`, `"eii"`, `"how far"`.

---

## Design Choices & What Could Break

### Design Choices
- **Separate `GHANA_RULES` checked after `RULES`:** Keeping Ghanaian patterns in `src/ghana_rules.py` avoids cluttering the student's Feature 1 `RULES` dictionary and guarantees existing phrases (`"hello"`, `"thanks"`, `"how are you?"`, `"bye"`) match `RULES` with identical wording and order.
- **Explicit Unicode + ASCII alternations:** Patterns like `r"\b(?:woezɔ|woezo)\b"` and `r"\b(?:ɛte sɛn|ete sen)\b"` work directly in Python 3's UTF-8 `re` engine (`\b` recognizes `ɛ`, `ɔ`, `ŋ` as word characters) without needing external normalization libraries.
- **Specific-before-general ordering inside `GHANA_RULES`:** `r"\bakpe kaka\b"` is placed before `r"\bakpe\b"` so `"Akpe kaka"` does not get shadowed by `"Akpe"`.
- **Opt-in `extra_words` in `SpellChecker`:** Passing `GHANA_WORDS` only in `run_chat()` prevents false typo alerts during chat without modifying `data/words.txt` or breaking Feature 5's `370,105`-word count assertions.

### What Could Break
- **Unlisted spelling variants or missing diacritics:** Users may type alternate regional spellings not listed in `GHANA_RULES` or `GHANA_WORDS`, which will fall through to Markov/mood replies or trigger a spelling suggestion.
- **Multi-phrase messages:** As with `RULES`, `GHANA_RULES` returns the first matching rule in insertion order, and if a message contains both an English `RULES` match and a Ghanaian phrase (e.g. `"Hello, akwaaba"`), the English `RULES` match wins first.
- **Terminal font / input encoding:** Python 3 handles `ɛ`, `ɔ`, `ŋ` natively in UTF-8, though a misconfigured non-UTF-8 terminal locale could fail to display or read those characters from keyboard input.

---

## Testing Plan
- Unit tests in `tests/test_ghana_flavour.py` verifying every listed rule (Unicode and ASCII), uppercase matching, `SpellChecker` handling of `ɛ`, `ɔ`, `ŋ` and acceptance of `GHANA_WORDS`, `RULES`-first priority, and `run_chat()` integration with temporary `history_dir` and `profile_path=None`.
- Record the measured rule count, variant pass count, and false-positive spell-check count in `validation.md` after running tests.
