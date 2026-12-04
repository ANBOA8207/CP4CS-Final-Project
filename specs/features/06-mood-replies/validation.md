# Feature 6: Mood-Based Reply Selection — Validation

## Test Cases

| # | Scenario / Input | Expected Behaviour / Output | What It Verifies |
|---|---|---|---|
| 1 | `set(POSITIVE_WORDS).isdisjoint(set(NEGATIVE_WORDS))` | `True` (0 overlapping keys) | Disjoint positive and negative word dictionaries |
| 2 | `"I feel happy and excited!"` (`happy`, `excited` in `POSITIVE_WORDS`; none in `NEGATIVE_WORDS`) | `score == 2`, `tone == "positive"`, reply is in `MOOD_REPLIES["positive"]` | Positive scoring & upbeat reply pool |
| 3 | `"Today feels sad and stressed"` (`sad`, `stressed` in `NEGATIVE_WORDS`; none in `POSITIVE_WORDS`) | `score == -2`, `tone == "negative"`, reply is in `MOOD_REPLIES["negative"]` | Negative scoring & calm/supportive reply pool |
| 4 | `"I read a book about clouds"` (0 words in either list) | `score == 0`, `tone == "neutral"`, reply is in `MOOD_REPLIES["neutral"]` | Zero score & neutral reply pool |
| 5 | Mixed (positive > negative): `"The day was great and fun, even though I was tired"` (`great`, `fun` positive; `tired` negative) | `score == 1`, `tone == "positive"`, reply is in `MOOD_REPLIES["positive"]` | Mixed message where positive outweighs negative |
| 6 | Mixed (negative > positive): `"I am glad you came, but I feel sad and worried"` (`glad` positive; `sad`, `worried` negative) | `score == -1`, `tone == "negative"`, reply is in `MOOD_REPLIES["negative"]` | Mixed message where negative outweighs positive |
| 7 | Mixed (equal tie): `"I feel happy and sad today"` (`happy` positive; `sad` negative) | `score == 0`, `tone == "neutral"`, reply is in `MOOD_REPLIES["neutral"]` | Mixed message where positive and negative cancel to zero |
| 8 | `MoodResponder().choose_reply("I feel happy", seed=42)` called twice | Both calls return the exact same reply from `MOOD_REPLIES["positive"]` | Seeded determinism |
| 9 | Rule priority with mood active: `""`, `"hello"`, `"bye"` | `""` -> `"Say something and I will reply."`; `"hello"` -> `"Hello! How can I help you today?"`; `"bye"` -> `"Goodbye! Have a great day."` | Exact wording from `src/responder.py` preserved |
| 10 | `run_chat()` with `"I feel happy and excited"`, `"I feel sad and worried"`, `"hello"`, `"bye"` | Prints `Model keys - bigram: 14735, trigram: 22936 (active: trigram)`; first reply starts with a `MOOD_REPLIES["positive"]` sentence; second starts with a `MOOD_REPLIES["negative"]` sentence; `"hello"` and `"bye"` return exact `src/responder.py` replies | End-to-end mood + Markov fallback and preserved rule replies |

## Verification Steps
1. Run all unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Expected: All tests across Features 1–6 pass with exit code `0`, and `history/` stays clean.

2. Run interactive CLI session:
   ```bash
   printf "I feel happy and excited!\nI feel sad and worried\nI feel happy and sad today\nhello\nbye\n" | python3 src/main.py
   ```
   Confirm upbeat, calm/supportive, and neutral fallback replies appear in order, followed by the exact greeting and farewell replies from `src/responder.py`.
