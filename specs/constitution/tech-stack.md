# Tech Stack

## Language & Runtime
- **Python 3.10+** (verified locally on **Python 3.15.2**).
- **Version control:** Git (verified locally on `git version 2.54.0`), one feature branch per milestone merged to `main`.

## Libraries & Dependencies
- **Required Features (1–7): Python Standard Library only**
  - `re` — regex pattern matching for the rule responder
  - `random` — seeded random selection for the Markov bigram/trigram generator
  - `string` — punctuation stripping and text normalization
  - `pathlib` / `os` — cross-platform file paths for `data/` and `history/`
  - `datetime` — timestamped transcript filenames (`history/session-YYYY-MM-DD-HHMM.txt`)
  - `collections` — word frequency counting (e.g., `Counter`)
  - `difflib` (or custom edit distance in pure Python; final choice documented in `05-spell-checker/plan.md`)
  - `unittest` — automated unit and validation tests
- **Extension (01-persistent-user-name): Python Standard Library only**
  - No external packages required; uses standard library modules (e.g., `json` and `pathlib`) to persist the user's name across separate sessions.

## Project Layout
- `specs/constitution/` — project-wide `mission.md`, `roadmap.md`, `tech-stack.md`
- `specs/features/01-...` to `07-...` — `requirements.md`, `plan.md`, `validation.md` per feature
- `specs/extensions/01-persistent-user-name/` — extension spec files (`requirements.md`, `plan.md`, `validation.md`)
- `EXTENSIONS.md` — extension write-up in project root
- `src/` — Python application source modules (with required attribution header on the main entry point)
- `data/` — training corpus (`.txt`, chosen for Feature 2), `SOURCES.md`, `words.txt`, `stopwords.txt`
- `history/` — saved conversation transcripts created at runtime
- `tests/` — automated `unittest` test suite

## Running & Testing
- **Run the app:** `python3 src/main.py` from the repository root.
- **Run tests:** `python3 -m unittest discover -s tests` from the repository root.
- **Manual validation:** Check CLI sessions and outputs against each feature's `validation.md`.
