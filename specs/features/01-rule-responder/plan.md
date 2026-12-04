# Feature 1: Rule Responder — Plan

## Architecture & Files
- `src/responder.py` — Contains the constants (`EMPTY_REPLY`, `FALLBACK_REPLY`), the rule table (`RULES`), and the reply lookup function (`find_reply`).
- `src/main.py` — Contains the required CS 212 attribution header comment (`ASSIGNMENT.md` Section 8), the terminal loop (`run_chat()`), and exit detection (`is_exit_command()`) for `bye` and `goodbye`.
- `tests/test_rule_responder.py` — `unittest` suite covering all rules, case-insensitivity, rule precedence, empty input, unexpected characters, exit detection, and fallback behaviour.

Only Python Standard Library modules (`re`, `unittest`) are used, per `specs/constitution/tech-stack.md`.

---

## STUDENT WRITES: Rule Table Data Structure (`src/responder.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Data structure choice:** A Python `dict[str, str]` named `RULES` mapping regex pattern strings to reply template strings.
- **Why a `dict`:**
  - Maps each regex pattern directly to its reply template in one readable lookup table.
  - A `dict` preserves insertion order, which makes rule priority predictable when iterating over `RULES.items()` from most specific to most general.
- **Planned rule table entries (in priority order):**
  1. `r"\bmy name is ([A-Za-z][A-Za-z'-]*)"` -> `"Nice to meet you, {0}."`
  2. `r"\b(bye|goodbye)\b"` -> `"Goodbye! Have a great day."`
  3. `r"\b(who are you|what are you|what is your name)\b"` -> `"I am a CS 212 rule-based chat bot."`
  4. `r"\bwhat can you do\b"` -> `"I can match patterns to reply to greetings, thanks, your name, and questions about me."`
  5. `r"\bhow are you\b"` -> `"I am doing well, thanks for asking!"`
  6. `r"\b(thanks|thank you)\b"` -> `"You're welcome!"`
  7. `r"\bhelp\b"` -> `"Try saying hello, telling me 'my name is ...', asking who I am, or typing 'bye' to exit."`
  8. `r"\b(hello|hi|hey)\b"` -> `"Hello! How can I help you today?"`
  9. `r"\b(sorry|apologize)\b"` -> `"No worries at all!"`

---

## STUDENT WRITES: Reply Lookup Function (`src/responder.py`)

> Marked `STUDENT WRITES` per `ASSIGNMENT.md`.

- **Signature:** `find_reply(message: str) -> str`
- **Constants:**
  - `EMPTY_REPLY = "Say something and I will reply."`
  - `FALLBACK_REPLY = "I'm not sure how to reply to that yet. Try saying 'help' or telling me your name."`
- **Planned algorithm:**
  1. Guard against non-string or empty/whitespace-only input: if `not message or not message.strip()`, return `EMPTY_REPLY`.
  2. Iterate over `pattern, template` in `RULES.items()` in insertion order.
  3. Run `re.search(pattern, message, re.IGNORECASE)`.
  4. On the first match:
     - If the match contains captured groups (`match.groups()`), format `template` with `*match.groups()` (for example, filling `{0}` with `"Ada"`).
     - Otherwise return `template` directly.
  5. If the loop finishes with no match, return `FALLBACK_REPLY`.

---

## CLI Chat Loop (`src/main.py`)
- Add the CS 212 header block (`Student`, `Help received`, `Tools used`, `Extension`) at the top of `src/main.py`.
- Implement `is_exit_command(message: str) -> bool` returning `True` when `re.fullmatch(r"(?:bye|goodbye)[!.]*", message.strip(), re.IGNORECASE)` matches, so exit detection matches the farewell rule.
- In `run_chat()`:
  1. Print a brief welcome line (e.g. `"Chat Bot ready. Type 'bye' to exit."`).
  2. Loop reading `user_input = input("You: ")`, catching `(EOFError, KeyboardInterrupt)` to print a newline and exit cleanly.
  3. Compute `reply = find_reply(user_input)` and print `f"Bot: {reply}"`.
  4. If `is_exit_command(user_input)` is `True`, break out of the loop.

## Viva Preparation ("Why" Question)
Be ready to explain from `src/responder.py`:
- Why rule insertion order in `RULES` determines behaviour (e.g., name capture before greeting).
- Why only the first matching rule executes when two patterns match the same input.

## Testing Plan
- Unit tests in `tests/test_rule_responder.py` testing `find_reply()` directly and `is_exit_command()` for both `bye` and `goodbye`.
- End-to-end manual CLI verification against all scenarios in `validation.md`.
