# Feature 3: Conversation Memory and Saved History — Requirements

## Overview
The app tracks each conversation in a `ChatSession` object, remembers the user's name across turns so the rule responder can personalize later replies, supports saving and loading transcripts in a line-based text format, and automatically saves the transcript to `history/` when the session ends.

## Functional Requirements

1. **Turn-by-Turn Transcript Memory (`ChatSession`)**
   - A `ChatSession` class stores the conversation transcript as an ordered list of `(speaker, text)` turns, where `speaker` is either `"user"` or `"bot"`.
   - Every user message and every bot reply in a chat session is appended to the transcript in order (including the final `bye`/`goodbye` turn and its farewell reply).
   - Multi-line or newline characters inside a turn's text are normalized to spaces so each turn occupies one line when saved.

2. **Remembering and Using the User's Name**
   - When the user shares their name (e.g. `"my name is Ada"`), `ChatSession` extracts and stores `user_name` (`"Ada"`). If the user states a new name later in the session, `user_name` updates to the new name.
   - While `user_name` is `None`, rule replies keep their exact default wording from `src/responder.py`.
   - Once `user_name` is known, the rule responder uses it in later replies:
     - Greeting (`hello` / `hi` / `hey`): `"Hello, <name>! How can I help you today?"`
     - Thanks (`thanks` / `thank you`): `"You're welcome, <name>!"`
     - Farewell (`bye` / `goodbye`): `"Goodbye, <name>! Have a great day."`
     - Name recall (`"what is my name"` / `"do you know my name"` / `"who am i"`): `"Your name is <name>."` (or `"You haven't told me your name yet."` when `user_name` is `None`).
   - Other rules (such as `"how are you?"`, `"who are you?"`, `"what can you do?"`, `"help"`, and `"sorry"`) keep their exact wording from `src/responder.py`.

3. **Saving and Loading Transcripts (`save` and `load`)**
   - `save(path)` writes the session transcript to a UTF-8 text file with one turn per line in the format `<speaker>: <text>`, for example:
     ```text
     user: hello
     bot: Hello! How can I help you today?
     ```
   - `load(path)` reads a saved transcript file back into the `ChatSession`, restoring all valid `(speaker, text)` turns in order and restoring `user_name` if a loaded user turn introduced their name.
   - Colons inside a message (e.g. `"user: meeting at 10:30"`) are preserved intact when loading.

4. **Automatic Save on Exit**
   - When the user ends the chat with `bye` or `goodbye` (case-insensitive, matching Feature 1's exit rule), the app records the farewell exchange and automatically saves the transcript to `history/` using a timestamped filename of the form `history/session-YYYY-MM-DD-HHMM.txt` (e.g. `history/session-2026-12-01-1430.txt`).
   - The app prints the saved file path so the user knows where the transcript was written.
