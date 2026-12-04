# Extension 2: Terminal Colours and Command Menu — Plan

## Architecture & Files
- `src/cli_ui.py` — Implements ANSI colour helpers (`should_use_color()`, `format_prompt()`, `format_bot_line()`) and slash-command parsing/execution (`parse_slash_command()`, `handle_slash_command()`).
- `src/main.py` — Uses `cli_ui` in `run_chat()` for coloured `"You: "` / `"Bot:"` / reply formatting and checks `parse_slash_command()` before startup name capture, spell checking, and `find_reply()`.
- `tests/test_colours_and_commands.py` — `unittest` suite testing TTY/non-TTY colour toggling, `NO_COLOR`, zero escape codes in captured non-TTY output, `/help`, `/clear`, `/history`, unknown `/command`, slash-containing normal sentences, and zero side effects on `session.turns`, `user_name`, `last_mood`, real `data/user_profile.json`, or `history/`.

Only Python Standard Library modules (`os`, `re`, `sys`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## Design Choices & What Could Break

### Design Choices
- **ANSI codes via `os` + `sys.stdout.isatty()`:** Using standard ANSI escape sequences (`\x1b[36m`, `\x1b[1;32m`, `\x1b[33m`, `\x1b[0m`) avoids third-party dependencies (`colorama`, `rich`) while keeping `should_use_color()` simple: enabled only when `stream.isatty()` is `True` and `os.environ.get("NO_COLOR", "") == ""`.
- **Strict standalone command regex:** `parse_slash_command()` matches `^\s*/([A-Za-z][A-Za-z0-9_-]*)\s*$`. Requiring a leading `/` followed by a single command token and optional trailing whitespace ensures normal sentences containing `/` (like `"tea/coffee"`, `"check /help later"`, or `"/home/user/notes.txt"`) are never misclassified as commands.
- **Pre-turn command routing:** Checking `parse_slash_command()` right after `input()` keeps commands out of `session.turns`, `spell_checker`, `user_name`, and `last_mood`, and leaves `awaiting_name` unchanged if the user runs `/help` before answering the startup name prompt.

### What Could Break
- **Terminals without ANSI colour support:** Very old terminals or Windows `cmd.exe` without virtual-terminal processing may display raw `[36m` characters even when `isatty()` is `True`; users on those terminals can set `NO_COLOR=1` to force plain text.
- **Colour contrast on light backgrounds:** Yellow reply text (`\x1b[33m`) can have lower contrast on bright white terminal themes; `NO_COLOR=1` or adjusting the ANSI code constant in `src/cli_ui.py` resolves this.
- **Commands with arguments:** Because `parse_slash_command()` matches standalone `/command` tokens to avoid false positives on paths or sentences, a command typed with trailing words (like `"/help please"`) falls through to normal chat rather than running `/help`.

---

## Module Design (`src/cli_ui.py`)
- **ANSI Constants:**
  - `RESET = "\x1b[0m"`
  - `USER_LABEL_COLOR = "\x1b[36m"` (cyan)
  - `BOT_LABEL_COLOR = "\x1b[1;32m"` (bold green)
  - `BOT_TEXT_COLOR = "\x1b[33m"` (yellow)
  - `CLEAR_SCREEN_ANSI = "\x1b[2J\x1b[H"`
- **Colour Functions:**
  - `should_use_color(stream: TextIO | None = None, environ: Mapping[str, str] | None = None) -> bool`:
    - Checks `target_stream = sys.stdout if stream is None else stream` and `env = os.environ if environ is None else environ`.
    - Returns `bool(getattr(target_stream, "isatty", lambda: False)()) and not env.get("NO_COLOR", "")`.
  - `format_prompt(use_color: bool) -> str`:
    - Returns `f"{USER_LABEL_COLOR}You: {RESET}"` when `use_color` is `True`, else `"You: "`.
  - `format_bot_line(reply: str, use_color: bool) -> str`:
    - Returns `f"{BOT_LABEL_COLOR}Bot:{RESET} {BOT_TEXT_COLOR}{reply}{RESET}"` when `use_color` is `True`, else `f"Bot: {reply}"`.
- **Command Functions:**
  - `COMMAND_PATTERN = re.compile(r"^\s*/([A-Za-z][A-Za-z0-9_-]*)\s*$")`
  - `parse_slash_command(message: str) -> str | None`:
    - Returns lowercased command name (e.g. `"help"`, `"clear"`, `"history"`) if `COMMAND_PATTERN.fullmatch(message)` matches, else `None`.
  - `handle_slash_command(command: str, session: ChatSession, use_color: bool) -> str`:
    - `"help"` -> multi-line command menu listing `/help`, `/clear`, `/history`, and `bye` / `goodbye`.
    - `"clear"` -> returns `CLEAR_SCREEN_ANSI` when `use_color` is `True`, else `"Screen cleared."`.
    - `"history"` -> returns `"No turns in this session yet."` if `not session.turns`, else numbered lines `f"{idx}. {speaker}: {text}"`.
    - Anything else -> `f"Unknown command '/{command}'. Type /help to see available commands."`.

## Chat Loop Integration (`src/main.py`)
- Compute `use_color = should_use_color()` at the start of `run_chat()`.
- Format startup `build_startup_lines(profile)` using `format_bot_line(line.removeprefix("Bot: "), use_color)`.
- Prompt with `input(format_prompt(use_color))`.
- Right after reading `user_input`:
  - `command = parse_slash_command(user_input)`
  - If `command is not None`:
    - `output = handle_slash_command(command, session, use_color=use_color)`
    - If `command == "clear"` and `use_color`: `print(output, end="")`
    - Else: `print(output)`
    - `continue` (skips spell checking, `find_reply`, `session.add_turn`, and `awaiting_name` consumption).
- Format normal bot replies with `format_bot_line(reply, use_color)`.

## Testing Plan
- Unit tests in `tests/test_colours_and_commands.py` covering all validation cases below using `tempfile.TemporaryDirectory` for `history_dir` and `profile_path`.
- Measure the number of commands tested and confirm zero `\x1b` escape codes appear in captured non-TTY / piped output, recording the measured result in `validation.md`.
