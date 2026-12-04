# Feature 2: Markov Text Generator — Validation

## Corpus Readiness Check
Verify `data/alice.txt` is present and produces a rich bigram map:
- Expected: `data/alice.txt` loads cleanly with > 20,000 total words and > 10,000 bigram keys.

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `clean_words("Hello, Alice! (Curiously) --")` | `["hello", "alice", "curiously"]` | Lowercasing, whitespace split, end-punctuation stripping, empty token removal |
| 2 | `count_words(["cat", "sat", "cat"])` | `{"cat": 2, "sat": 1}` | `STUDENT WRITES` word counting |
| 3 | `build_successor_map(["a", "b", "c", "a", "b", "d"])` | `{("a", "b"): ["c", "d"], ("b", "c"): ["a"], ("c", "a"): ["b"]}` | `STUDENT WRITES` tuple-keyed bigram successor map |
| 4 | Corpus `"the cat sat on the mat and the cat slept"` with `seed=42`, input `"tell me"` (no matching bigram) | Same 2 runs with `seed=42` produce the exact same string every time (including random start bigram) | Seeded determinism & random start bigram |
| 5 | Corpus containing `"alice was very tired and she ran away quickly now"` (chain >= 15 words), input `"alice was happy"` | Reply begins with `"alice was ..."` and has exact length `15` words (`REPLY_WORD_COUNT`) | User-bigram start priority & fixed 15-word length |
| 6 | Corpus `"one two three four"` (dead-end after `"four"`), input `"one two"` | `"one two three four"` (4 words, stops early cleanly) | Early stop when bigram key has no successors |
| 7 | Missing or empty corpus file (`Path("data/does_not_exist.txt")`), input `"Tell me a story"` | Returns `FALLBACK_REPLY` without raising an exception | Crash safety on missing/empty corpus |
| 8 | Input `"hello"` (with Markov generator active) | `"Hello! How can I help you today?"` | Rule responder still takes priority over Markov |
| 9 | Input `""` (with Markov generator active) | `"Say something and I will reply."` | Empty input rule preserved |
| 10 | Input `"Tell me about Wonderland"` (unmatched by rules, with `data/alice.txt`) | Generates a lowercase Markov reply of up to 15 words from *Alice's Adventures in Wonderland* | End-to-end rule fallback to Markov generator |
| 11 | Input `"bye"` | `"Goodbye! Have a great day."` and exits cleanly | Exit command preserved |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests
   ```
   Expected: All tests in `tests/test_rule_responder.py` and `tests/test_markov_generator.py` pass with exit code `0`.

2. Run interactive CLI session:
   ```bash
   python3 src/main.py
   ```
   Test a greeting (`"hello"`), a phrase matching *Alice* (`"down the rabbit"`), an unrelated phrase (`"tell me a dream"`), and `"bye"` to confirm rule-first routing, Markov fallback replies, and clean exit.
