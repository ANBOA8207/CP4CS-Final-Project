# Feature 6: Mood-Based Reply Selection — Requirements

## Overview
The app scores the emotional tone of each user message using positive and negative word dictionaries and selects an appropriately toned reply from a mood reply dictionary whenever the rule responder does not match.

## Functional Requirements

1. **Positive and Negative Word Dictionaries**
   - The app maintains a `POSITIVE_WORDS` dictionary and a `NEGATIVE_WORDS` dictionary, storing each word as a dictionary key.
   - The two dictionaries are strictly disjoint (no word appears in both lists).

2. **Message Mood Scoring**
   - Each user message is normalized using `clean_words(message)` (split on whitespace, lowercased, leading/trailing punctuation stripped).
   - Every occurrence of a word in `POSITIVE_WORDS` adds `+1`, and every occurrence of a word in `NEGATIVE_WORDS` subtracts `1`, so `score = positive_count - negative_count`.
   - When a message contains words from **both** lists, every matched positive and negative word contributes to the net difference:
     - More positive than negative words (`score > 0`) -> `"positive"` tone.
     - More negative than positive words (`score < 0`) -> `"negative"` tone.
     - Equal counts (`score == 0`, including 0 of each) -> `"neutral"` tone.

3. **Mood Reply Pools**
   - Reply pools are stored in a dictionary `MOOD_REPLIES` keyed by tone (`"positive"`, `"negative"`, `"neutral"`):
     - `"positive"` -> upbeat replies.
     - `"negative"` -> calm and supportive replies.
     - `"neutral"` -> neutral conversational replies.
   - Selecting a mood reply supports an optional random `seed` so tests are repeatable.

4. **Integration with Rule Responder and Markov Fallback**
   - Empty input (`""` / `"   "`) still returns `"Say something and I will reply."`.
   - Matching rules from Features 1 and 3 still take priority over mood-based fallback.
   - When no rule matches in `run_chat()`, the fallback selects a reply from `MOOD_REPLIES[tone]` matching the message's score and appends the Markov reply when available (`"<mood_reply> <markov_reply>"`), or returns `<mood_reply>` alone if the Markov model is unavailable.
   - All spell checking, session memory, and `bye`/`goodbye` auto-save behaviour from Features 1–5 remain intact.
