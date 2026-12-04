# Feature 4: Trigram Model — Validation

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `build_trigram_map(["a", "b", "c", "d", "a", "b", "c", "e"])` | `{("a", "b", "c"): ["d", "e"], ("b", "c", "d"): ["a"], ("c", "d", "a"): ["b"], ("d", "a", "b"): ["c"]}` | Tuple-keyed trigram successor map |
| 2 | Corpus `"a b c d e"` with `model_type="trigram"` vs `model_type="bigram"` | Both produce valid string replies (up to `REPLY_WORD_COUNT` words); invalid `model_type="quadgram"` raises `ValueError` | Model setting switches between bigram and trigram and validates input |
| 3 | Corpus `"x a b c d e f"`, `model_type="trigram"`, input `"a b c"`, `word_count=6` | `"a b c d e f"` (starts with `"a b c"`, 6 words) | User-trigram start priority |
| 4 | Corpus `"a b c d e c d"`, `model_type="trigram"`, input `"a b c"`, `word_count=9` | `"a b c d e c d e c"` (final trigram `("e", "c", "d")` has zero trigram successors and falls back to bigram `("c", "d") -> "e"`, then resumes trigram `("c", "d", "e") -> "c"`) | Per-step trigram-to-bigram fallback and resuming trigram lookup |
| 5 | Corpus `"one two three four"`, `model_type="trigram"`, input `"one two three"` | `"one two three four"` (stops cleanly when neither trigram nor fallback bigram has successors) | Early stop when both trigram and bigram have no successors |
| 6 | Corpus `"the white rabbit ran past the queen and the white rabbit looked back"`, `model_type="trigram"`, `seed=42`, input `"tell me"` | Two runs with `seed=42` produce the exact same reply | Seeded determinism in trigram mode |
| 7 | `MarkovGenerator.from_file(Path("data/alice.txt"))` | `len(generator.successor_map) == 14735` and `len(generator.trigram_map) == 22936` | Real corpus key-count comparison on `data/alice.txt` |
| 8 | Missing corpus (`Path("data/does_not_exist.txt")`), `model_type="trigram"`, input `"Tell me a story"` | `find_reply(...)` returns `"I'm not sure how to reply to that yet. Try saying 'help' or telling me your name."` without crashing | Crash safety on missing corpus |
| 9 | `run_chat()` startup output with `data/alice.txt` and input `"hello"` then `"bye"` | Prints `"Model keys - bigram: 14735, trigram: 22936 (active: trigram)"`, then `"Bot: Hello! How can I help you today?"` and `"Bot: Goodbye! Have a great day."` | Startup key-count display and preserved rule-first wording from `src/responder.py` |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–4 pass with exit code `0`, and `history/` stays clean.

2. Compare bigram and trigram CLI sessions:
   ```bash
   printf "down the rabbit hole\ntell me a story\nbye\n" | python3 src/main.py --model bigram
   printf "down the rabbit hole\ntell me a story\nbye\n" | python3 src/main.py --model trigram
   ```
   Confirm both modes print `"Model keys - bigram: 14735, trigram: 22936 (active: ...)"`, generate Markov replies for unmatched inputs, and exit cleanly on `bye`.
