# Extension 2: Terminal Colours and Command Menu — Requirements

## Overview
Add ANSI terminal colour formatting for the `"You:"` prompt, `"Bot:"` label, and bot reply text (auto-disabled outside interactive terminals or when `NO_COLOR` is set), plus a slash-command menu checked before the rule responder. All Features 1–7 and Extension 1 continue working unchanged.

## Functional Requirements

1. **Terminal Colours (ANSI Escape Codes)**
   - When colour output is enabled, the app uses standard ANSI escape sequences so:
     - The `"You: "` prompt label uses its own colour (cyan).
     - The `"Bot:"` label uses its own colour (bold green).
     - The bot's reply text uses its own colour (yellow).
   - **Automatic disable:** Colours are switched off automatically whenever:
     - `sys.stdout` is not a TTY (`not sys.stdout.isatty()`, such as piped output, file redirection, or `unittest` streams), OR
     - the `NO_COLOR` environment variable is set and non-empty.
   - When colours are off, the app emits plain text with zero `\x1b` escape codes, preserving identical output for tests and piped runs.

2. **Pre-Rule Slash Command Menu**
   - Input is checked for a slash command **before** startup name capture, spell checking, and the rule responder.
   - Supported commands (case-insensitive, surrounding whitespace ignored):
     - `/help` — Lists the available commands (`/help`, `/clear`, `/history`, and `bye`/`goodbye` to exit).
     - `/clear` — Clears the terminal screen using ANSI clear-and-home (`\x1b[2J\x1b[H`) when colour/TTY is active, or prints `"Screen cleared."` (with zero escape codes) when piped/non-TTY or `NO_COLOR` is set.
     - `/history` — Prints the current session's turns recorded so far (e.g. `1. user: hello`), or `"No turns in this session yet."` if empty.
     - Unknown `/<name>` (e.g. `/foo`) — Prints `"Unknown command '/foo'. Type /help to see available commands."`
   - **Normal sentences with slashes are NOT commands:** Inputs such as `"tea/coffee"`, `"use /help to see commands"`, `"/path/to/file is missing"`, or `"/ is a slash"` must pass through to normal chat (rules/Markov/mood) rather than triggering the command handler.

3. **Zero Side Effects on Session State**
   - Commands are **not** added to `ChatSession.turns`, do **not** appear in saved `history/` transcripts, do **not** affect `user_name` or `compute_session_mood()`, and do **not** consume the Extension 1 startup name prompt.

4. **Preservation of Features 1–7 & Extension 1**
   - All existing rule replies, Markov/trigram generation, session saving, spell checking, mood scoring, history analysis, and Extension 1 cross-session persistence behave identically.
   - All tests use temporary directories and never read or write the real `data/user_profile.json` or `history/`.
