# Feature 1: Rule Responder — Validation

## Test Cases

| # | Input | Expected Output | What It Verifies |
|---|---|---|---|
| 1 | `""` | `Say something and I will reply.` | Empty input handling |
| 2 | `"   "` | `Say something and I will reply.` | Whitespace-only treated as empty |
| 3 | `"hello"` | `Hello! How can I help you today?` | Greeting rule |
| 4 | `"HeLLo there"` | `Hello! How can I help you today?` | Case-insensitive matching |
| 5 | `"my name is Ada"` | `Nice to meet you, Ada.` | Name capture rule |
| 6 | `"MY NAME IS Ada."` | `Nice to meet you, Ada.` | Case-insensitive capture without trailing punctuation |
| 7 | `"Hello, my name is Ada"` | `Nice to meet you, Ada.` | Rule priority (name capture precedes greeting) |
| 8 | `"who are you?"` | `I am a CS 212 rule-based chat bot.` | Bot identity rule |
| 9 | `"what can you do?"` | `I can match patterns to reply to greetings, thanks, your name, and questions about me.` | Capabilities rule |
| 10 | `"how are you?"` | `I am doing well, thanks for asking!` | Well-being rule |
| 11 | `"thank you!"` | `You're welcome!` | Thanks rule |
| 12 | `"help"` | `Try saying hello, telling me 'my name is ...', asking who I am, or typing 'bye' to exit.` | Help rule |
| 13 | `"sorry about that"` | `No worries at all!` | Apology rule |
| 14 | `"Tell me about Neptune"` | `I'm not sure how to reply to that yet. Try saying 'help' or telling me your name.` | Fallback reply when no rule matches |
| 15 | `".*+?[]()\\^$|"` | `I'm not sure how to reply to that yet. Try saying 'help' or telling me your name.` | No crash on regex metacharacters / unexpected symbols |
| 16 | `"bye"` (or `"BYE!"`) | `Goodbye! Have a great day.` followed by clean exit | Farewell rule & `bye` loop termination |
| 17 | `"goodbye"` (or `"Goodbye."`) | `Goodbye! Have a great day.` followed by clean exit | Farewell rule & `goodbye` loop termination |

## Verification Steps
1. Run unit tests:
   ```bash
   python3 -m unittest discover -s tests
   ```
   Expected: All tests in `tests/test_rule_responder.py` pass with exit code `0`.

2. Run interactive CLI session:
   ```bash
   python3 src/main.py
   ```
   Enter inputs 1–17 above (testing `bye` and `goodbye` in separate runs) and verify each printed `Bot:` reply matches the table and exits cleanly without errors.
