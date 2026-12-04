# Feature 5: Spell Checker — Requirements

## Overview
The app loads a dictionary of known English words from `data/words.txt` into a `set` and checks each user message for unknown words, printing the closest known-word suggestion when a close match exists without interrupting normal bot replies.

## Functional Requirements

1. **Word List Loading (`set`)**
   - On startup, the app loads known words from `data/words.txt` (one word per line, normalized to lowercase and stripped of whitespace) into a Python `set`.
   - Membership checks against the known-word dictionary use that `set`.
   - If `data/words.txt` is missing or empty, the app starts safely without crashing and skips printing spelling suggestions.

2. **Tokenization & Filtering**
   - User input is split into words, lowercased, and stripped of leading and trailing punctuation (matching `clean_words` in `src/markov.py`).
   - Only alphabetic tokens (`word.isalpha()`) are spell-checked; numbers, timestamps, and punctuation-only tokens are ignored.
   - Repeated occurrences of the same unknown word within a single message produce only one suggestion, preserving first-seen order.

3. **Closest-Word Suggestions**
   - For each alphabetic word in the user's message that is not in the known-word `set`, the app looks for the closest known word among dictionary words whose length is within 2 characters of the unknown word, using `difflib.get_close_matches` with similarity `cutoff=0.6`.
   - If no close match meets the cutoff (e.g. random gibberish like `"zzzzqqqq"`), no suggestion is produced for that token.
   - Before printing the bot's reply, the app prints any found suggestion(s) in the terminal:
     - Single suggestion: `Spelling suggestion: '<word>' -> '<suggestion>'`
     - Multiple suggestions: `Spelling suggestions: '<word1>' -> '<suggestion1>', '<word2>' -> '<suggestion2>'`
   - If all alphabetic words in the message are known (or the input is empty), no spelling suggestion line is printed.

4. **Preserved Chat Behaviour**
   - Rule matching, Markov/trigram fallback, session memory, transcript saving (which records only the `user` and `bot` turns), and `bye`/`goodbye` exit behaviour continue working unchanged.
