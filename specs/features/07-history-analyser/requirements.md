# Feature 7: History Analyser — Requirements

## Overview
The app includes a transcript history analyser that reads a saved conversation from `history/` (chosen by filename or numbered menu), counts word frequencies across the **user's turns only**, optionally excludes common words from `data/stopwords.txt`, and prints up to the 10 most common words and their counts.

## How the User Starts the Analyser
- The user starts the analyser via a **command-line option** on `src/main.py`:
  - `python3 src/main.py --analyse` (interactive transcript selection and stopword prompt), or
  - `python3 src/main.py --analyse <filename>` (with optional `--include-stopwords` flag to keep stopwords without prompting).
- Running `python3 src/main.py` without `--analyse` starts the normal interactive chat loop unchanged.

## Functional Requirements

1. **Choosing a Saved Transcript**
   - When `--analyse` is run without a filename, the app lists all `.txt` files in `history/` sorted alphabetically as a numbered list (`1. <filename>`).
   - The user can select a file either by its 1-based number (e.g. `1`) or by its filename (e.g. `session-2026-12-04-1419.txt`).
   - If `history/` has no `.txt` files or does not exist, the app prints `"No saved transcripts found."` and exits cleanly without crashing.
   - If the chosen number or filename is invalid or missing, the app prints `"Invalid transcript selection."` and exits cleanly without crashing.

2. **User-Turns-Only Word Counting**
   - The analyser reads the transcript using `ChatSession().load(path)`.
   - Only turns where `speaker == "user"` are counted; all `bot` turns are ignored.
   - Words are normalized using `clean_words(text)` (lowercased, split on whitespace, leading/trailing punctuation stripped, empty tokens skipped).

3. **Optional Stopword Filtering**
   - Stopwords are loaded from `data/stopwords.txt` (one word per line, lowercased and stripped) into a `set`.
   - By default (or when the user answers `y` / presses Enter at `"Ignore stopwords? (y/n) [y]: "`), any word in the stopword `set` is excluded before counting.
   - When the user chooses `n` (or passes `--include-stopwords`), all cleaned user words are counted.
   - If `data/stopwords.txt` is missing or empty, the analyser proceeds safely without crashing (treating the stopword set as empty).

4. **Top 10 Most Common Words Output**
   - The analyser prints up to the 10 most frequent user words sorted by descending count (breaking ties alphabetically by word), formatted as:
     ```text
     Top 10 user words in <filename> (<mode>):
     1. <word>: <count>
     ```
     where `<mode>` is `stopwords ignored` or `all words`.
   - If no countable user words remain (e.g. empty session or all words were stopwords), it prints `"No matching user words found in <filename>."`.
