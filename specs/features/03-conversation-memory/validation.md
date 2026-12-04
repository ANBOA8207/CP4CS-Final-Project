# Feature 3: Conversation Memory and Saved History — Validation

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `session = ChatSession()`, add `("user", "hello")` and `("bot", "Hello! How can I help you today?")` | `session.turns == [("user", "hello"), ("bot", "Hello! How can I help you today?")]` | Turn storage as `(speaker, text)` list |
| 2 | `find_reply("what is my name?")` with `user_name=None` | `"You haven't told me your name yet."` | Default name-recall reply before name is known |
| 3 | Turn 1: `"my name is Ada"` -> Turn 2: `"hello"` | Turn 1: `"Nice to meet you, Ada."`; Turn 2: `"Hello, Ada! How can I help you today?"` | Name captured in session and used in later greeting |
| 4 | After `"my name is Ada"`, input `"what is my name?"` | `"Your name is Ada."` | Name recall after name is stored |
| 5 | After `"my name is Ada"`, input `"thank you!"` | `"You're welcome, Ada!"` | Personalized thanks reply |
| 6 | After `"my name is Ada"`, input `"how are you?"` | `"I am doing well, thanks for asking!"` | Non-personalized rules keep exact wording from `src/responder.py` |
| 7 | After `"my name is Ada"`, input `"bye"` | `"Goodbye, Ada! Have a great day."` | Personalized farewell reply |
| 8 | `session.save(path)` on a 2-turn session | File exists with exact lines:<br>`user: hello`<br>`bot: Hello! How can I help you today?` | `STUDENT WRITES` `save()` line format |
| 9 | `loaded = ChatSession().load(path)` from saved file containing `"user: my name is Ada"` and `"user: time is 10:30"` | `loaded.turns` matches original turns, `"time is 10:30"` keeps its colon, and `loaded.user_name == "Ada"` | `STUDENT WRITES` `load()` round-trip, `split(": ", 1)`, and name restoration |
| 10 | `build_history_path(Path("history"), datetime(2026, 12, 1, 14, 30))` | `Path("history/session-2026-12-01-1430.txt")` | Timestamped filename format |
| 11 | Interactive `run_chat()` session: `"my name is Ada"`, `"thanks"`, `"bye"` | Prints `"Nice to meet you, Ada."`, `"You're welcome, Ada!"`, `"Goodbye, Ada! Have a great day."`, saves `history/session-YYYY-MM-DD-HHMM.txt` containing all 6 turns, and exits cleanly | End-to-end memory and auto-save on `bye` |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1, 2, and 3 pass with exit code `0`, with no leftover files created in `history/`.

2. Run interactive CLI session:
   ```bash
   python3 src/main.py
   ```
   Enter `"my name is Ada"`, `"hello"`, `"what is my name?"`, `"thanks"`, and `"bye"`. Confirm the personalized replies, confirm a new `history/session-YYYY-MM-DD-HHMM.txt` file is created, and inspect its contents to verify one `speaker: text` line per turn.
