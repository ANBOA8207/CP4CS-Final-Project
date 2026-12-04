# Extension 1: Persistent User Name and Session Mood — Validation

> All tests below use temporary directories (`tempfile.TemporaryDirectory`) and never read or write the real `data/user_profile.json` or `history/` files.

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `load_profile(tmpdir / "missing.json")` | Returns `UserProfile(user_name=None, last_mood=None)` without raising an exception | Missing profile crash safety |
| 2 | Corrupt JSON (`"{bad json"`), non-dict JSON (`"[1, 2]"`), and invalid mood (`'{"user_name": "Angel", "last_mood": "angry"}'`) | Corrupt/non-dict return `(None, None)`; invalid mood keeps `user_name="Angel"` and resets `last_mood=None` | Safe recovery from corrupt or invalid JSON |
| 3 | Session 1 (no saved profile): bot asks `"Bot: Hi! What is your name?"`, user types `"angel"`, then `"hello"`, then `"I feel happy and excited"`, then `"bye"` | Replies `"Bot: Nice to meet you, Angel."`, `"Bot: Hello, Angel! How can I help you today?"`, positive mood + Markov reply, `"Bot: Goodbye, Angel! Have a great day."`; saves `{"user_name": "Angel", "last_mood": "positive"}` | Bare name capture with capitalization, in-session wording from `src/responder.py`, and positive session mood saved |
| 4 | Session 2 (using profile from Test 3): user immediately types `"thanks"`, `"I feel sad and worried"`, `"bye"` | Startup prints `"Bot: Welcome back, Angel! Last time we chatted, your mood seemed positive."`; `"thanks"` replies `"Bot: You're welcome, Angel!"`; exit updates `last_mood` to `"negative"` | Cross-session name + mood greeting and mood update across sessions |
| 5 | Startup name variants (fresh profile): `"I'm angel"` and `"my name is ada"` | `"I'm angel"` -> `"Nice to meet you, Angel."` (saves `"Angel"`); `"my name is ada"` -> `"Nice to meet you, Ada."` (saves `"Ada"`) | `"I'm <Name>"` and `"my name is <Name>"` support with capitalization |
| 6 | Startup bare-word filter: fresh profile receives `"ok"`, `"yes"`, `"tired"`, `"hello"`, `"bye"` | None of `"ok"` (stopword), `"yes"` (stopword), `"tired"` (`NEGATIVE_WORDS`), `"hello"` (rule), or `"bye"` (exit rule) is saved as a name; `profile.user_name` stays `None` and `last_mood` becomes `"negative"` | Stopwords, mood words, and rules are never saved as names |
| 7 | `compute_session_mood` with `"I feel happy and excited"` (`+2`) and `"I feel tired"` (`-1`) | Net score `+1` -> `"positive"`; equal `+1` and `-1` -> `"neutral"`; net `-1` -> `"negative"`; bot turns ignored | Feature 6 scoring across user turns only |
| 8 | Mid-session `"I'm tired"` after startup name is already known | Treated as negative mood (`score = -1`), does NOT overwrite `user_name` | Mid-session `"I'm ..."` does not hijack name |
| 9 | Existing Features 1–7 test suite | `python3 -m unittest discover -s tests -v` passes all tests with zero modifications to real `data/user_profile.json` or `history/` | Zero regression in Features 1–7 |

## Measured Result
- **Profile JSON size on disk:** **54 bytes** for `{"user_name": "Angel", "last_mood": "positive"}` (formatted with 2-space indent + trailing newline).
- **Automated suite & verification run:** **81/81** tests passed (`python3 -m unittest discover -s tests -v` in 4.710s), including **7/7** tests in `tests/test_persistent_user_name.py` and the two-session verification script above, with real `data/user_profile.json` and `history/` untouched.

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–7 and Extension 1 pass with exit code `0`, and neither `data/user_profile.json` nor `history/` is touched by the tests.

2. Run the temporary-directory two-session verification script (working with `src.` imports from the repository root, leaving real `data/user_profile.json` and `history/` untouched):
   ```bash
   python3 -c '
   import tempfile
   from pathlib import Path
   from unittest.mock import patch
   from src.main import run_chat

   with tempfile.TemporaryDirectory() as tmpdir:
       profile = Path(tmpdir) / "user_profile.json"
       with patch("builtins.input", side_effect=["angel", "I feel happy and excited", "bye"]):
           run_chat(history_dir=tmpdir, profile_path=profile)
       print("Saved profile:", profile.read_text(encoding="utf-8").strip())
       print("Profile bytes:", profile.stat().st_size)
       print("---")
       with patch("builtins.input", side_effect=["thanks", "bye"]):
           run_chat(history_dir=tmpdir, profile_path=profile)
   '
   ```
   Confirm Session 1 asks for the user's name, capitalizes and saves `"Angel"` and `"positive"`, and Session 2 greets `"Welcome back, Angel! Last time we chatted, your mood seemed positive."` and replies `"You're welcome, Angel!"`.
