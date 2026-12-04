# Extension 3: Ghanaian Greetings and Phrases — Validation

> All tests below use temporary directories (`tempfile.TemporaryDirectory`) and never read or write the real `data/user_profile.json` or `history/` files.

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | Twi welcome & time-of-day greetings: `"Akwaaba"`, `"Maakye"`, `"Maaha"`, `"Maadwo"` | Each returns a reply containing both the Twi greeting and its English meaning (`Welcome!`, `Good morning!`, `Good afternoon!`, `Good evening!`) | Twi greeting rules |
| 2 | Twi how-are-you & response (Unicode + ASCII): `"Ɛte sɛn?"`, `"Ete sen?"`, `"Me ho yɛ"`, `"Me ho ye"` | `"Ɛte sɛn?"` and `"Ete sen?"` reply `"Me ho yɛ! (I am fine!) Thanks for asking."`; `"Me ho yɛ"` and `"Me ho ye"` match the response rule | Special letter `ɛ` and ASCII `e` matching |
| 3 | Twi thanks & goodbyes (Unicode + ASCII): `"Medaase"`, `"Yɛbɛhyia"`, `"Yebehyia"`, `"Nante yie"` | `"Medaase"` replies with `"thank you"` meaning; `"Yɛbɛhyia"` / `"Yebehyia"` and `"Nante yie"` reply with goodbye + English meaning (`is_exit_command` stays `False`) | Twi thanks, goodbyes, and ASCII fallback |
| 4 | Ewe welcome & thanks (Unicode + ASCII): `"Woezɔ"`, `"Woezo"`, `"Akpe"`, `"Akpe kaka"` | `"Woezɔ"` and `"Woezo"` return welcome + English meaning; `"Akpe kaka"` matches the `"Thank you very much!"` rule before `"Akpe"` (`"Thank you!"`) | Special letter `ɔ`, ASCII `o`, and rule order |
| 5 | Ghanaian chat words: `"chale"`, `"eii"`, `"how far"` | Each returns a friendly reply including its English meaning | Ghanaian chat expressions |
| 6 | Uppercase Unicode matching & `SpellChecker` with `ɛ`, `ɔ`, `ŋ`: `find_ghana_reply("ƐTE SƐN")`, `find_ghana_reply("WOEZƆ")`, and `SpellChecker.from_file(extra_words=GHANA_WORDS).check_message("Ɛte sɛn Woezɔ ŋ")` | `"ƐTE SƐN"` and `"WOEZƆ"` match via `re.IGNORECASE` (returning `"Me ho yɛ! ..."` and `"Woezɔ! ..."`), and `check_message` processes `ɛ`, `ɔ`, and `ŋ` without raising an error | `re.IGNORECASE` on non-English letters and `SpellChecker` safety with `ɛ`, `ɔ`, `ŋ` |
| 7 | `SpellChecker.from_file(extra_words=GHANA_WORDS).check_message(...)` across all listed Ghanaian phrases (Unicode and ASCII) | Returns `[]` (0 spelling suggestions) for all listed Ghanaian words, while `"wondrland"` still suggests `"wonderland"` | Zero false-positive spell-check flags |
| 8 | Existing `RULES` priority: `"hello"`, `"Hello, akwaaba"`, `"bye"` | `"hello"` and `"Hello, akwaaba"` return `"Hello! How can I help you today?"`; `"bye"` returns `"Goodbye! Have a great day."` | Existing rules keep exact order and wording |
| 9 | `run_chat(history_dir=tmpdir, profile_path=None)` with `"Akwaaba"`, `"Ete sen?"`, `"Woezɔ"`, `"bye"` | Prints Ghanaian replies with zero spelling suggestions and exits cleanly on `"bye"` | End-to-end CLI integration |

## Measured Result
- **Ghanaian rules & vocabulary:** **15** rules in `GHANA_RULES` and **25** words in `GHANA_WORDS` (covering all listed Twi, Ewe, and Ghanaian chat phrases in Unicode and ASCII forms).
- **False spelling suggestions:** **0** (`Spelling suggestions count: 0` in the verification script and `[]` across all listed phrases in `test_validation_7_spell_checker_ignores_ghana_words_keeps_typos`).
- **Automated test suite:** **97/97** tests passed (`python3 -m unittest discover -s tests -v` in 7.358s), including **9/9** tests in `tests/test_ghana_flavour.py`, leaving real `data/user_profile.json` and `history/` untouched.

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–7 and Extensions 1–3 pass with exit code `0`, and neither `data/user_profile.json` nor `history/` is touched.

2. Run the Ghanaian phrases verification script (leaving real `data/user_profile.json` and `history/` untouched):
   ```bash
   python3 -c '
   import io, tempfile
   from unittest.mock import patch
   from src.main import run_chat

   with tempfile.TemporaryDirectory() as tmpdir:
       out = io.StringIO()
       with patch("builtins.input", side_effect=["Akwaaba", "Ete sen?", "Me ho ye", "Yebehyia", "Woezɔ", "Woezo", "Akpe kaka", "chale", "bye"]), patch("sys.stdout", out):
           run_chat(history_dir=tmpdir, profile_path=None)
       text = out.getvalue()
       print(text)
       print("Spelling suggestions count:", text.count("Spelling suggestion"))
   '
   ```
   Confirm every Ghanaian phrase gets its expected reply and `Spelling suggestions count: 0`.
