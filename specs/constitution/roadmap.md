# Roadmap

All features are built in order using spec-driven development (`requirements.md`, `plan.md`, `validation.md` first), each on its own Git branch merged into `main` after passing validation. When generating replies, the rule responder is checked first, falling back to the Markov generator (and later mood-based selection) when no rule matches.

## Phase 1: Core Chat Engine (In Class)
1. **01-rule-responder** (`specs/features/01-rule-responder/`)
   - Case-insensitive regex rule table (8+ rules including greeting, farewell, thanks, bot info, name capture) with fallback and empty-input handling, stopping on `bye`.
   - `STUDENT WRITES`: rule table data structure and reply-lookup function.
2. **02-markov-generator** (`specs/features/02-markov-generator/`)
   - Load and normalize a public-domain training text from `data/`, build a bigram successor map (`tuple -> list`), and generate fixed-length (default 15 words) replies seeded from user bigrams or a deterministic random seed when no rule matches.
   - `STUDENT WRITES`: word counting and successor map construction.
3. **03-conversation-memory** (`specs/features/03-conversation-memory/`)
   - `ChatSession` class storing `(speaker, text)` turns, remembering the user's name across turns for rule replies, supporting `save(path)` / `load(path)` in `speaker: text` line format, and auto-saving to `history/session-YYYY-MM-DD-HHMM.txt` on `bye`.
   - `STUDENT WRITES`: `save` and `load` file I/O methods.

## Phase 2: Language, Mood & Analysis (Outside Class)
4. **04-trigram-model** (`specs/features/04-trigram-model/`)
   - Extend the Markov generator to support 3-word (trigram) keys with a configurable bigram/trigram setting, per-step fallback from trigram to bigram when no successors exist, and startup reporting of key counts for comparison.
5. **05-spell-checker** (`specs/features/05-spell-checker/`)
   - Load known words from `data/words.txt` into a `set` for fast membership checks and print closest-word spelling suggestions for unknown input tokens using a documented string-distance function.
   - `STUDENT WRITES`: word list loading and set membership check.
6. **06-mood-replies** (`specs/features/06-mood-replies/`)
   - Maintain positive and negative word lists as dictionary keys (or sets), score each user message (`positive - negative`), and select from positive/calm-supportive/neutral reply pools when falling back (with defined handling when both positive and negative words appear).
7. **07-history-analyser** (`specs/features/07-history-analyser/`)
   - Let the user select a saved transcript from `history/` by filename or numbered menu, count words in `user` turns only (optionally excluding `data/stopwords.txt`), and display the top 10 most frequent words and counts.

## Phase 3: Extension
8. **01-persistent-user-name** (`specs/extensions/01-persistent-user-name/`, branch `persistent-user-name`, and `EXTENSIONS.md`)
   - On startup, ask for the user's name if none is saved (accepting a bare name like `"Angel"`, `"I'm Angel"`, or `"my name is Ada"` while keeping rule priority intact and ignoring stopwords/mood words on bare inputs), or greet a returning user by name and mention the overall mood (`positive`, `negative`, or `neutral` via Feature 6 scoring) from their last session.
   - Store both fields in `data/user_profile.json` using the Python standard library `json` module, recovering safely from missing or corrupt files without altering Features 1–7 behaviour.
9. **02-colours-and-commands** (`specs/extensions/02-colours-and-commands/`, branch `colours-and-commands`, and `EXTENSIONS.md`)
   - Colour `"You:"`, `"Bot:"`, and bot reply text with ANSI escape codes from the standard library when writing to a real terminal (automatically disabled when piped/redirected, in tests, or when `NO_COLOR` is set).
   - Add a pre-rule slash-command menu (`/help`, `/clear`, `/history`, and unknown `/command` error) that ignores slashes inside normal sentences and does not record commands into session turns, mood, or name.
10. **03-ghana-flavour** (`specs/extensions/03-ghana-flavour/`, branch `ghana-flavour`, and `EXTENSIONS.md`)
    - Add a dedicated rule table in `src/ghana_rules.py` for Twi, Ewe, and Ghanaian chat phrases (each with a reply and English meaning, supporting both Unicode letters `ɛ`, `ɔ` and plain ASCII spellings), checked after existing `RULES` so existing rules keep their exact order and replies.
    - Register Ghanaian phrase words as known words for `SpellChecker` in `run_chat()` so they are never flagged as misspelled, without changing Features 1–7 or Extensions 1–2.
