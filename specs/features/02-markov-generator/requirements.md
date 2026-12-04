# Feature 2: Markov Text Generator — Requirements

## Overview
The app learns word-transition patterns from a plain-text public-domain corpus in `data/` and generates Markov-chain replies whenever the Feature 1 rule responder does not match the user's message.

## Functional Requirements

1. **Rule-First Routing with Markov Fallback**
   - Empty or whitespace-only input still returns `"Say something and I will reply."`.
   - Matching rules from Feature 1 (name capture, `bye`/`goodbye`, greetings, thanks, bot info, etc.) continue to take priority over the Markov generator.
   - When no rule matches the user's input, the app generates a reply using the Markov text generator instead of the static fallback message.
   - If the training file is missing, empty, or contains fewer than two words, the app falls back safely to the static fallback reply without crashing.

2. **Corpus Loading & Normalization**
   - On startup, the app loads the training text from `data/alice.txt` (UTF-8 plain text).
   - Text is split on whitespace into words, converted to lowercase, and stripped of leading and trailing punctuation. Empty tokens resulting from punctuation-only strings are discarded.

3. **Bigram Successor Map**
   - The generator builds a successor map from consecutive words in the corpus.
   - Each key is a 2-word tuple `(word1, word2)` (a bigram).
   - Each value is a list of every word that immediately followed `(word1, word2)` in the training text (preserving duplicates so more common continuations are chosen more often).

4. **Reply Generation & Fixed Length**
   - Generated replies have a fixed target length controlled by one named constant: `REPLY_WORD_COUNT = 15`.
   - Starting from a 2-word bigram `(w1, w2)`, the generator repeatedly picks a random next word from `successor_map[(w1, w2)]`, appends it, and shifts the window to `(w2, next_word)`.
   - Generation stops early only if the current bigram key has no successors in the map.

5. **User-Seeded Starting Bigram**
   - The user's message is normalized using the same word-cleaning rules.
   - If any consecutive 2-word pair from the cleaned user message exists as a key in the successor map, generation starts from the first such matching bigram.
   - Otherwise, generation starts from a randomly chosen bigram key from the successor map.

6. **Deterministic Seed Support**
   - The generator accepts an optional integer `seed` parameter so tests (or debugging runs) with the same seed and input produce the exact same reply every time.
