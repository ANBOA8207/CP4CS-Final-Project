# Feature 7: History Analyser — Validation

> All tests below create temporary transcript files inside `tempfile.TemporaryDirectory` and never read or modify real `history/` files.

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `list_history_files(tmpdir)` containing `session-2026-12-04-1419.txt`, `session-2026-12-04-1429.txt`, `notes.md` | `[tmpdir/session-2026-12-04-1419.txt, tmpdir/session-2026-12-04-1429.txt]` (sorted `.txt` files only) | Listing saved transcripts |
| 2 | `resolve_history_choice("2", files, tmpdir)` and `resolve_history_choice("session-2026-12-04-1419.txt", files, tmpdir)` | Returns the 2nd file by number and the 1st file by filename; `"99"` and `"missing.txt"` return `None` | Selection by number or filename and invalid-choice handling |
| 3 | Transcript with `user: hello rabbit`, `bot: Hello! How can I help you today?`, `user: rabbit!`, `bot: Goodbye! Have a great day.` (with `stopwords={"hello"}` vs `None`) | With `stopwords=None`: `[("rabbit", 2), ("hello", 1)]`; with `stopwords={"hello"}`: `[("rabbit", 2)]`; `"today"` and `"goodbye"` from bot turns are never counted | User-turns-only counting, optional stopword removal, and `src/responder.py` bot turns ignored |
| 4 | Transcript with 12 distinct user words (`w01`..`w12`) with varying counts and alphabetical ties | Returns exactly 10 `(word, count)` items sorted by `(-count, word)` | Top-10 cap and deterministic alphabetical tie-breaking |
| 5 | `data/stopwords.txt` readiness & real stopword filtering on `user: apple rabbit` + `user: the rabbit jumped and the rabbit carrot` | Loads 1,298 stopwords including `"the"`, `"and"`, `"i"`, `"a"`, `"is"`, `"hello"`, `"ran"`; `analyse_transcript(..., ignore_stopwords=True)` returns `[("rabbit", 3), ("apple", 1), ("carrot", 1), ("jumped", 1)]` | Real `data/stopwords.txt` filtering and alphabetical tie-breaking |
| 6 | Empty `tmpdir` (no `.txt` files) passed to `run_analyser(history_dir=tmpdir)` | Prints `"No saved transcripts found."` without raising an exception | Crash safety on empty history folder |
| 7 | Missing `stopwords_path` passed to `analyse_transcript(..., stopwords_path=Path("data/no_stopwords.txt"))` | Completes safely and counts all user words without crashing | Crash safety on missing stopwords file |
| 8 | Interactive `run_analyser(history_dir=tmpdir)` with user inputs `"1"` and `"n"` (include stopwords) on `user: hello rabbit` + `user: the rabbit ran and the rabbit jumped` | Lists `1. ...`, prints `Top 10 user words in ... (all words):` followed by `1. rabbit: 3`, `2. the: 2`, `3. and: 1`, `4. hello: 1`, `5. jumped: 1`, `6. ran: 1` (ties sorted alphabetically) | End-to-end numbered menu, include-stopwords flow, and alphabetical tie sorting |
| 9 | `parse_args(["--analyse", "session-2026-12-04-1419.txt", "--include-stopwords"])` | `args.analyse == "session-2026-12-04-1419.txt"` and `args.include_stopwords is True`; `parse_args([])` leaves `args.analyse is None` | CLI flag routing preserves default chat mode |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–7 pass with exit code `0`, and `history/` stays untouched.

2. Run the analyser verification example against a temporary transcript directory (working with the project's `src.` module imports from the repository root, leaving `history/` clean):
   ```bash
   python3 -c '
   import tempfile
   from pathlib import Path
   from unittest.mock import patch
   from src.session import ChatSession
   from src.analyser import run_analyser

   with tempfile.TemporaryDirectory() as tmpdir:
       s = ChatSession()
       s.add_turn("user", "hello rabbit")
       s.add_turn("bot", "Hello! How can I help you today?")
       s.add_turn("user", "the rabbit ran and the rabbit jumped")
       s.add_turn("bot", "Goodbye! Have a great day.")
       s.save(Path(tmpdir) / "session-2026-12-04-1500.txt")
       with patch("builtins.input", side_effect=["1", "n"]):
           run_analyser(history_dir=tmpdir)
       print("---")
       with patch("builtins.input", side_effect=["1", "y"]):
           run_analyser(history_dir=tmpdir)
   '
   ```
   Observed output:
   ```text
   Saved transcripts:
   1. session-2026-12-04-1500.txt
   Top 10 user words in session-2026-12-04-1500.txt (all words):
   1. rabbit: 3
   2. the: 2
   3. and: 1
   4. hello: 1
   5. jumped: 1
   6. ran: 1
   ---
   Saved transcripts:
   1. session-2026-12-04-1500.txt
   Top 10 user words in session-2026-12-04-1500.txt (stopwords ignored):
   1. rabbit: 3
   2. jumped: 1
   ```
