# Mission

## Purpose
This project is a Python terminal chat application built for CS 212 (Computer Programming for CS, Semester 1 2026-27) using spec-driven development. It combines two complementary reply mechanisms—a regex-based rule responder checked first, with a Markov-chain text generator trained on a public-domain corpus as fallback when no rule matches—alongside conversation memory, transcript persistence, spelling suggestions, mood-aware reply selection, transcript analysis, and cross-session name memory.

## Users
- **Primary user:** A person interacting with the chat app in a command-line terminal to hold conversations, test replies, and inspect saved chat transcripts.
- **Student developer / reviewer:** The CS 212 student building, verifying, and explaining every component (including all `STUDENT WRITES` sections) during viva assessments.

## Core Principles
- **Spec-driven:** Every feature and extension is specified in `requirements.md`, `plan.md`, and `validation.md` before implementation. If code and spec disagree, the spec wins until updated.
- **Explainable and honest:** Every data structure, algorithm, and trade-off—especially `STUDENT WRITES` code—must be clear enough to explain without AI assistance.
- **Graceful handling:** Unexpected, empty, misspelled, or out-of-vocabulary inputs produce clear, safe replies without crashing.

## What the App Must Never Do
- **Never crash on user input:** Empty lines, punctuation-only messages, unknown words, or unmatched patterns must be handled cleanly with defined fallbacks.
- **Never use unpermitted training texts or copied code:** `data/` must contain only public-domain or self-authored texts (documented in `data/SOURCES.md`) and licensed/open word lists—never copyrighted books, song lyrics, or another person's code.
- **Never store or expose sensitive secrets:** Transcripts saved in `history/` (and the user's saved name for cross-session greeting) are stored locally on disk only; the app makes no network calls and collects no external telemetry.
- **Never bypass the spec or `STUDENT WRITES` boundaries:** Generated code must stay faithful to the approved feature specs, and `STUDENT WRITES` components must be authored by the student.
