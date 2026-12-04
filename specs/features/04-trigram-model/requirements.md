# Feature 4: Trigram Model — Requirements

## Overview
Extend the Markov text generator from Feature 2 so it can generate replies from 3-word (trigram) keys as well as 2-word (bigram) keys, fall back to a bigram key on any step where a trigram key has no successors, let a setting choose between bigram and trigram mode, and print both key counts at startup.

## Functional Requirements

1. **Trigram Successor Map**
   - From the cleaned corpus words, the generator builds a trigram successor map in addition to the existing bigram successor map.
   - Each key in the trigram map is a 3-word tuple `(word1, word2, word3)`, and each value is a list of every word that immediately followed those three words in the training text (preserving duplicates for frequency weighting).

2. **Configurable Model Setting (`bigram` or `trigram`)**
   - A configuration setting (`DEFAULT_MODEL_TYPE`, defaulting to `"trigram"`) selects `"bigram"` or `"trigram"` mode, and `MarkovGenerator` / `run_chat()` / CLI (`--model bigram|trigram`) allow switching between both modes.
   - Both `"bigram"` and `"trigram"` modes produce replies of up to `REPLY_WORD_COUNT` (15) words when no rule matches.
   - An invalid model type raises a clear `ValueError` rather than silently failing.

3. **Trigram Starting Key & Per-Step Bigram Fallback**
   - In `"trigram"` mode:
     - If the cleaned user message contains any 3-word sequence that exists as a key in the trigram map, generation starts from the first such trigram.
     - Otherwise, generation starts from a randomly chosen trigram key (or falls back to a bigram key if the corpus has fewer than 4 words and no trigrams exist).
     - On each generation step, the generator looks up `(result[-3], result[-2], result[-1])` in the trigram map.
     - If that trigram key has no successors, the generator falls back to the bigram key `(result[-2], result[-1])` in the bigram map for that single step, then resumes checking the new trigram key on the following step.
     - Generation stops early only if neither the trigram key nor the fallback bigram key has any successors.

4. **Startup Model Comparison Output**
   - When the chat app starts (`run_chat()`), it prints the number of keys in both the bigram and trigram models along with the active mode (e.g. `Model keys - bigram: 14735, trigram: 22936 (active: trigram)`), so the two models can be compared directly.

5. **Preserved Rule-First Routing & Session Behaviour**
   - Empty input, rule matching, in-session name memory, and transcript auto-saving on `bye`/`goodbye` continue to behave identically to Features 1–3.
