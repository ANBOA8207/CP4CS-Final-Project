# CS 212 Chat App

A Python terminal chat application built with spec-driven development. It checks regex rules first, falls back to mood-aware Markov text generation trained on a public-domain book, checks spelling, saves session transcripts, analyses saved history, and adds three extensions.

## Required Features
1. **Rule responder (`01-rule-responder`):** Matches user input against case-insensitive regex rules and falls back safely.
2. **Markov text generator (`02-markov-generator`):** Generates up to 15-word replies from a bigram successor map learned from `data/alice.txt`.
3. **Conversation memory (`03-conversation-memory`):** Tracks `(speaker, text)` turns, remembers the user's name, and saves transcripts to `history/` on exit.
4. **Trigram model (`04-trigram-model`):** Supports 3-word trigram keys with per-step bigram fallback and prints model key counts at startup.
5. **Spell checker (`05-spell-checker`):** Checks alphabetic words against a `set` loaded from `data/words.txt` and suggests close matches.
6. **Mood-based replies (`06-mood-replies`):** Scores messages using positive and negative word dictionaries to pick upbeat, supportive, or neutral replies.
7. **History analyser (`07-history-analyser`):** Counts words in `user` turns only from saved transcripts, optionally ignoring `data/stopwords.txt`.

## Extensions
1. **Persistent user name & mood (`01-persistent-user-name`):** Remembers the user's name and last session mood across runs in `data/user_profile.json`.
2. **Colours & commands (`02-colours-and-commands`):** Adds ANSI terminal colours (auto-disabled when piped or with `NO_COLOR`) and pre-rule `/help`, `/clear`, and `/history` commands.
3. **Ghana flavour (`03-ghana-flavour`):** Adds Twi, Ewe, and Ghanaian chat rules with English meanings, Unicode/ASCII support, and spell-checker compatibility.

## How to Run
- Start chat (default trigram model):
  ```bash
  python3 src/main.py
  ```
- Choose bigram or trigram Markov model:
  ```bash
  python3 src/main.py --model bigram
  python3 src/main.py --model trigram
  ```
- Analyse a saved transcript from `history/` (interactive menu or by filename):
  ```bash
  python3 src/main.py --analyse
  python3 src/main.py --analyse session-2026-12-04-1419.txt --include-stopwords
  ```

## How to Run Tests
```bash
python3 -m unittest discover -s tests
```

## Project Layout
- `specs/` — Constitution (`constitution/`) and feature/extension specs (`features/`, `extensions/`)
- `src/` — Python application modules (`main.py`, `responder.py`, `markov.py`, `session.py`, `spellcheck.py`, `mood.py`, `analyser.py`, `user_profile.py`, `cli_ui.py`, `ghana_rules.py`)
- `data/` — Training corpus (`alice.txt`), word list (`words.txt`), stopwords (`stopwords.txt`), and attribution (`SOURCES.md`)
- `history/` — Timestamped saved chat transcripts
- `tests/` — `unittest` suite for all features and extensions

## Data Sources
All external text and word lists are public-domain or permissively licensed and documented in [data/SOURCES.md](data/SOURCES.md):
- **Training text (`data/alice.txt`):** *Alice's Adventures in Wonderland* by Lewis Carroll (Project Gutenberg #11, Public Domain)
- **Word list (`data/words.txt`):** `words_alpha.txt` from `dwyl/english-words` (The Unlicense)
- **Stopwords (`data/stopwords.txt`):** `stopwords-en.txt` from `stopwords-iso/stopwords-en` (MIT License)
