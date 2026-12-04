# Extension 1: Persistent User Name and Session Mood — Requirements

## Overview
Extend the chat app so it remembers the user's name and the overall mood of their last completed session across separate runs, storing both in a single JSON file under `data/` using only the Python standard library. All Features 1–7 remain unchanged in behaviour.

## Functional Requirements

1. **Startup Greeting & Name Prompt**
   - When `run_chat()` starts with persistence enabled:
     - **If no name is saved:** the bot immediately greets and asks for the user's name:
       `Bot: Hi! What is your name?`
       - If the user replies with a bare name (e.g. `"Angel"` or `"angel"`), `"I'm Angel"` / `"I am Angel"`, or `"my name is Ada"`, the bot extracts and capitalizes the name (e.g. `"Angel"`, `"Ada"`), saves it, remembers it for the session, and replies:
         `Bot: Nice to meet you, <name>.`
       - **Rules still come first:** if the user replies with empty input (`""`), an exit command (`"bye"` / `"goodbye"`), or a matching rule (`"hello"`, `"help"`, `"who are you?"`, `"thanks"`, etc.), the rule responder handles it normally and does **not** treat that message as a name.
       - **Stopwords and mood words are not saved as bare names:** bare words (or `"I'm <word>"` values) that appear in `data/stopwords.txt`, `POSITIVE_WORDS`, or `NEGATIVE_WORDS` (such as `"ok"`, `"yes"`, or `"tired"`) are not saved as names and instead fall through to normal reply generation.
       - If the user replies with an unmatched multi-word sentence (e.g. `"I feel happy today"`), normal fallback (mood + Markov) runs and no bogus name is saved.
     - **If a name is already saved:** the bot greets the returning user by name on startup (`Bot: Welcome back, <name>!`) and pre-loads `session.user_name` so all rule replies during the session immediately use their name.

2. **Cross-Session Mood Tracking**
   - When a session finishes (`bye` / `goodbye`), the app calculates the overall mood of that session across **user turns only** by summing `score_mood(text)` (from Feature 6) and mapping the total score via `classify_mood(total_score)` to `"positive"`, `"negative"`, or `"neutral"`.
   - That mood is saved alongside `user_name` in the JSON profile file.
   - At the start of the next session, if a valid `last_mood` is saved, the bot mentions it in the startup greeting:
     - With a saved name: `Bot: Welcome back, <name>! Last time we chatted, your mood seemed <last_mood>.`
     - Without a saved name (if only mood was saved): `Bot: Last time we chatted, your mood seemed <last_mood>.` followed by `Bot: Hi! What is your name?`

3. **JSON Persistence & Crash Safety**
   - Both fields are stored in `data/user_profile.json` using Python's standard library `json` module:
     ```json
     {
       "user_name": "Angel",
       "last_mood": "positive"
     }
     ```
   - If the user updates their name mid-session (e.g. `"my name is Grace"`), the updated name is capitalized and saved.
   - If `data/user_profile.json` is missing, empty, unreadable, contains invalid JSON, has a non-object root (e.g. `[]`), or has invalid field values (e.g. non-string `user_name` or invalid `last_mood`), the app recovers safely with default `None` values without crashing.

4. **Preservation of Features 1–7**
   - Rules still take first priority over Markov/mood fallback.
   - Features 1–7 (`src/responder.py`, `src/markov.py`, `src/session.py`, `src/spellcheck.py`, `src/mood.py`, `src/analyser.py`) keep their exact existing behaviour and wording.
   - Existing unit tests use `profile_path=None` (and Extension 1 tests use `tempfile.TemporaryDirectory`) so automated tests never read or write the real `data/user_profile.json` or `history/`.
