# Feature 5: Spell Checker — Validation

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `load_word_list(tmp_file)` with lines `"Apple\n\n  banana \n"` | Returns `{"apple", "banana"}` (a `set`) | `STUDENT WRITES` word list loading, stripping, lowercasing, blank-line skip |
| 2 | `load_word_list(Path("data/does_not_exist.txt"))` | Returns empty `set()` without crashing | Missing word list crash safety |
| 3 | `is_known_word("Apple", {"apple", "banana"})` vs `is_known_word("aple", {"apple", "banana"})` | `True` for `"Apple"`, `False` for `"aple"` | `STUDENT WRITES` case-insensitive `set` membership check |
| 4 | `SpellChecker({"hello", "world", "python"}).check_message("Helloo, wrld! 123")` | `[("helloo", "hello"), ("wrld", "world")]` | Punctuation stripping, numeric token skip, closest-match suggestions |
| 5 | `SpellChecker({"hello", "world"}).check_message("helloo helloo")` | `[("helloo", "hello")]` (only one suggestion for repeated typo) | Deduplication preserving order |
| 6 | `SpellChecker({"cat", "hippopotamus"}).suggest_word("zzzzqqqq")` and `suggest_word("catsup")` vs `"cat"` (`len` diff > 2) | `None` for `"zzzzqqqq"` (below `cutoff=0.6`, no `0.0` fallback); words differing by > 2 in length are excluded by the length index | Length-within-2 pruning and `cutoff=0.6` enforcement |
| 7 | `format_suggestions([("helloo", "hello")])` and `format_suggestions([("helloo", "hello"), ("wrld", "world")])` | `"Spelling suggestion: 'helloo' -> 'hello'"` and `"Spelling suggestions: 'helloo' -> 'hello', 'wrld' -> 'world'"` | Singular and plural suggestion formatting |
| 8 | `SpellChecker.from_file(Path("data/words.txt"))` readiness & real lookup | Loads `370,105` words; `"hello"`, `"a"`, `"i"`, `"wonderland"` are known; `"helloo"`, `"wondrland"`, `"rabitt"` are unknown and suggest `"hello"`, `"wonderland"`, `"rabbit"` | Real `data/words.txt` loading and verified misspellings |
| 9 | `run_chat()` with `"wondrland rabitt"`, `"hello"`, `"bye"` | Prints `Model keys - bigram: 14735, trigram: 22936 (active: trigram)`, prints `"Spelling suggestions: 'wondrland' -> 'wonderland', 'rabitt' -> 'rabbit'"` before `Bot: ...`, prints no spelling suggestion for `"hello"` (`"Bot: Hello! How can I help you today?"`), and exits with `"Bot: Goodbye! Have a great day."` | End-to-end CLI integration and preserved wording from `src/` |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–5 pass with exit code `0`, and `history/` stays clean.

2. Run interactive CLI session (using a temporary history dir or checking `history/` afterwards):
   ```bash
   printf "wondrland rabitt\nhello\nhelloo\nbye\n" | python3 src/main.py
   ```
   Confirm spelling suggestions appear only for `"wondrland"`, `"rabitt"`, and `"helloo"`, while `"hello"` and `"bye"` trigger no spelling suggestions and produce the exact replies from `src/responder.py`.
