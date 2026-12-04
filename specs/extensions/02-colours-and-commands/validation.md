# Extension 2: Terminal Colours and Command Menu — Validation

> All automated tests below use temporary directories (`tempfile.TemporaryDirectory`) and never read or write the real `data/user_profile.json` or `history/` files.

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `should_use_color()` with fake TTY (`isatty() -> True`, no `NO_COLOR`) vs `NO_COLOR="1"` vs non-TTY (`io.StringIO`) | `True` for TTY without `NO_COLOR`; `False` when `NO_COLOR="1"` or when stream is not a TTY | Automatic colour enabling/disabling |
| 2 | `format_prompt(True)` / `format_bot_line("Hello!", True)` vs `use_color=False` | With `True`: contains distinct ANSI codes for `You: `, `Bot:`, and `Hello!`; with `False`: exact plain `"You: "` and `"Bot: Hello!"` with zero `\x1b` | Distinct ANSI colours vs clean plain text |
| 3 | `parse_slash_command()` on `"/help"`, `"  /CLEAR "`, `"/history"`, `"/foo"`, `"tea/coffee"`, `"use /help"`, `"/path/to/file is bad"`, `"/ is a slash"` | Returns `"help"`, `"clear"`, `"history"`, `"foo"` for standalone commands; returns `None` for all four normal sentences containing slashes | Pre-rule command parsing without false positives |
| 4 | `run_chat(history_dir=tmpdir, profile_path=None)` with `"/help"` -> `"/history"` -> `"hello"` -> `"/history"` -> `"/clear"` -> `"/unknown"` -> `"bye"` | `/help` lists commands; first `/history` prints `"No turns in this session yet."`; second `/history` shows only `"1. user: hello"` and `"2. bot: Hello! How can I help you today?"`; `/clear` prints `"Screen cleared."` (non-TTY); `/unknown` suggests `/help`; saved transcript contains only `hello` and `bye` turns (no commands) | Command execution and zero side effects on `session.turns` or `history/` |
| 5 | `run_chat()` with Extension 1 active (`profile_path=tmpdir / "user_profile.json"`): `"/help"` before answering name prompt, then `"angel"`, then `"bye"` | Startup asks `"Bot: Hi! What is your name?"`; `"/help"` prints command menu without saving `"help"` as name; `"angel"` then saves `"Angel"` and replies `"Bot: Nice to meet you, Angel."` | Commands checked before startup name prompt without consuming it |
| 6 | Normal sentence with slash (`"tea/coffee"`) in `run_chat(history_dir=tmpdir, profile_path=None)` | Treated as normal chat (mood + Markov fallback), recorded in `session.turns`, NOT treated as a command | Normal sentences with `/` reach chat responder |
| 7 | Automated non-TTY `run_chat(history_dir=tmpdir, profile_path=profile)` with captured `io.StringIO` stdout and inputs `["angel", "/help", "hello", "/history", "/clear", "/oops", "bye"]` | Output contains `0` ANSI escape codes (`"\x1b" not in output`) while exercising all commands and Extension 1 | Piped/non-TTY output contains zero escape codes without touching real `data/user_profile.json` or `history/` |

## Measured Result
- **Commands & non-commands tested:** **4** slash-command paths tested (`/help`, `/history`, `/clear`, and unknown `/oops`), plus **4** slash-containing normal sentences (`"tea/coffee"`, `"use /help"`, `"/path/to/file is bad"`, `"/ is a slash"`) verified to pass through to normal chat.
- **Escape codes in non-TTY / piped output:** **0** ANSI escape codes (`ANSI escape count: 0` in captured non-TTY output).
- **Automated test suite:** **88/88** tests passed (`python3 -m unittest discover -s tests -v` in 5.763s), including **7/7** tests in `tests/test_colours_and_commands.py`, leaving real `data/user_profile.json` and `history/` untouched.

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–7 and Extensions 1–2 pass with exit code `0`, and neither `data/user_profile.json` nor `history/` is touched.

2. Run the automated non-TTY verification script (working with `src.` imports from the repository root, leaving real `data/user_profile.json` and `history/` untouched):
   ```bash
   python3 -c '
   import io, tempfile
   from pathlib import Path
   from unittest.mock import patch
   from src.main import run_chat

   with tempfile.TemporaryDirectory() as tmpdir:
       profile = Path(tmpdir) / "user_profile.json"
       out = io.StringIO()
       with patch("builtins.input", side_effect=["angel", "/help", "hello", "/history", "/clear", "/oops", "bye"]), patch("sys.stdout", out):
           run_chat(history_dir=tmpdir, profile_path=profile)
       text = out.getvalue()
       print(text)
       print("ANSI escape count:", text.count("\x1b"))
   '
   ```

3. *(Optional manual check)* Piped CLI test:
   ```bash
   printf "angel\n/help\nhello\nbye\n" | python3 src/main.py
   ```
   Note: Running `python3 src/main.py` directly writes a real transcript file in `history/` and updates `data/user_profile.json`.
