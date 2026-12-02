# CS 212 Final Project: Chat App

This project runs for the rest of CS 212 (Computer Programming for CS), Semester 1 2026-27. You will build a Python chat app, one feature at a time, and then extend it in a direction you choose. You will use an AI coding agent to write the specifications and most of the code, guided by your instructions. Some parts you must write yourself, and you must be able to explain every part you submit.

The app has two kinds of intelligence. The first is a rule responder that matches what the user types against patterns. The second is a Markov text generator that learns from a training text and produces new replies. You will decide how the two work together and explain the trade-offs. The app also remembers the conversation, saves it to a file, and analyses saved transcripts.

## 1. What you will build

You will implement all seven features below, in order. Each one builds on the ones before it.

| # | Feature | Concepts | Built |
|---|---|---|---|
| 1 | Rule responder | Regular expressions, dictionaries | In class |
| 2 | Markov text generator | Lists, dictionaries, tuples | In class |
| 3 | Conversation memory and saved history | Classes, file input and output | In class |
| 4 | Trigram model | Markov chains with longer keys | Outside class |
| 5 | Spell checker | Sets, string distance | Outside class |
| 6 | Mood-based reply selection | Dictionaries, scoring | Outside class |
| 7 | History analyser | Reading files, counting words | Outside class |

After the seven features, you will complete at least one **extension** of your own design (Section 5). Extensions are where you explore beyond the specification.

## 2. Setup

Install these before you start:

1. **Antigravity.** The AI coding agent we recommend for this project. It has a generous free tier.
2. **Python 3.10 or later.** Check with `python3 --version`.
3. **Git.** Check with `git --version`.

Then create the project:

```
mkdir chat-app
cd chat-app
git init
```

Create the folders for your specifications and project files:

```
chat-app/
  README.md                 (your own project readme, updated as you go)
  EXTENSIONS.md             (write-up of your extension, Section 5)
  specs/
    constitution/
      mission.md
      roadmap.md
      tech-stack.md
    features/
      01-rule-responder/          requirements.md, plan.md, validation.md
      02-markov-generator/        requirements.md, plan.md, validation.md
      03-conversation-memory/     requirements.md, plan.md, validation.md
      04-trigram-model/           requirements.md, plan.md, validation.md
      05-spell-checker/           requirements.md, plan.md, validation.md
      06-mood-replies/            requirements.md, plan.md, validation.md
      07-history-analyser/        requirements.md, plan.md, validation.md
    extensions/
      NN-your-extension/          requirements.md, plan.md, validation.md
  src/                      (your Python code)
  data/                     (training text, word lists, SOURCES.md)
  history/                  (saved transcripts, created by the app)
  tests/                    (optional, but recommended)
```

## 3. How to work: spec-driven development

The specification is the main artifact. The agent builds from it, and you change it when the behaviour needs to change.

**Step 1: The constitution.** Ask the agent to write three files before any code.

- `mission.md`: what the chat app is for, who uses it, and what it must never do.
- `roadmap.md`: the features in order. This matches the feature list in Section 4 and the extension you plan in Section 5.
- `tech-stack.md`: the Python version, the libraries you use, and how you will run and test the app. The required features use the standard library only. If an extension needs another library, name it here and say why in your extension plan.

**Step 2: Each feature.** Before you build a feature, ask the agent to write three files in its folder.

- `requirements.md`: what the feature must do, written as behaviour a user would see.
- `plan.md`: how you will build it, including the data structures you chose and why.
- `validation.md`: how you will check it works, with example inputs and expected outputs.

**Step 3: Build and check.** Give the three files to the agent and ask it to implement the feature. Run the app, check the output against `validation.md`, and fix the spec if the behaviour is wrong. Then commit the feature to Git on its own branch before you start the next one.

**Changing a spec.** When the behaviour needs to change, edit `requirements.md` first, then ask the agent to update the code to match. Run the program again and check it against `validation.md`. If the code and the spec disagree, the spec wins until you decide otherwise.

**Student-written parts.** Some parts of the code are marked `STUDENT WRITES` in each feature below. The agent will not write those for you. They include data structure choices, file reading and writing, and basic functions and classes. You must write them yourself. Students who cannot explain their own code will lose marks in the viva.

The DeepLearning.AI example repository (listed in Section 11) shows the three-file format. Its example project is in JavaScript, so use it for the structure of the specs only. Your app is in Python.

## 4. Required features

Each feature ends with a **Why** question. You must be able to answer it in the viva, without AI, using your own code.

### Feature 1: Rule responder

*Concepts: regular expressions (Think Python, Chapter 8), dictionaries (Chapter 10).*

The app reads one line at a time and prints a reply. It stops when the user types `bye`.

- The rule table maps regular-expression patterns to reply templates. It has at least eight rules, including a greeting, a farewell, thanks, a question about the bot, and a rule that captures a name: "my name is Ada" gets "Nice to meet you, Ada."
- Matching ignores case.
- If no rule matches, the app gives a fallback reply. It never crashes on unexpected input.
- Empty input gets the reply "Say something and I will reply."

`STUDENT WRITES:` the rule table's data structure and the function that finds the reply for a message.

**Why:** Why does the order of the rules matter, and what happens if two patterns match the same message?

### Feature 2: Markov text generator

*Concepts: lists, dictionaries and tuples (Think Python, Chapters 9 to 12). Chapter 12 covers the Markov chain text generator.*

The app learns from a training text and generates replies from it.

- It loads the training text from a file in `data/` (the choice of text is explained in Section 6).
- It splits the text into words, lowercases them, and strips punctuation from the ends.
- It builds a **successor map**. Each key is a tuple of two consecutive words (a bigram). Each value is a list of the words that followed that pair in the text.
- It generates a reply of a fixed number of words, set by one named constant (default 15). It stops early only if it reaches a key with no successors.
- It starts from a bigram that appears in the user's message when one exists. Otherwise it starts from a random bigram.
- It accepts a random seed, so that a test can give the same output every time.

`STUDENT WRITES:` the word counting and the construction of the successor map.

**Why:** Why must the key be a tuple and not a list? What does it mean that a word appears twice in a successor list?

### Feature 3: Conversation memory and saved history

*Concepts: classes (Think Python, Chapters 14 and 15), file input and output (Chapter 13).*

A `ChatSession` class keeps the conversation and writes it to a file.

- The session stores the transcript as a list of turns. Each turn records the speaker (`user` or `bot`) and the text.
- Every user message and every bot reply is added to the transcript.
- Once the user tells the bot their name, the session remembers it, and the rule responder can use it in later replies.
- A `save(path)` method writes the transcript to a text file with one turn per line, in the form `user: hello`. A `load(path)` method reads such a file back into a session.
- When the user types `bye`, the session saves to `history/` under a timestamped filename, for example `history/session-2026-12-01-1430.txt`.

`STUDENT WRITES:` the file reading and writing methods (`save` and `load`).

**Why:** Why does the file store one turn per line? How does that format make feature 7 easier or harder?

### Feature 4: Trigram model

*Concepts: Markov chains with longer keys (Chapter 12, exercises 2 to 5).*

- The Markov generator from feature 2 can use keys made of three consecutive words (a trigram) instead of two.
- A setting chooses bigram or trigram. Both produce replies.
- If a trigram key has no successors, the generator falls back to a bigram key for that step.
- The app prints the number of keys in each model when it starts, so you can compare them.

**Why:** Why does a longer key cost more memory, and what does it gain? Use your own counts from the same corpus. If you did not measure them, say "not measured."

### Feature 5: Spell checker

*Concepts: sets and dictionaries, string distance (Chapters 10 and 12).*

- The app loads a word list from `data/words.txt`, one word per line. You may use any list of common words that you have the right to use.
- For each word in the user's input that is not in the list, the app prints a suggestion: the closest known word.
- "Closest" is measured by a distance function that you can explain. Either write one (for example, edit distance) or use the standard library's `difflib`, and say in your plan which you chose and why.
- The lookup of known words uses a set.

`STUDENT WRITES:` the loading of the word list and the membership check.

**Why:** Why is a set lookup faster than scanning a list? For a word list of 100,000 words, roughly how many comparisons does each approach make for a missing word?

### Feature 6: Mood-based reply selection

*Concepts: dictionaries and scoring (Chapter 10).*

- The app keeps a positive word list and a negative word list. Store each list as dictionary keys (or as a set).
- For each user message, the score is the number of positive words minus the number of negative words.
- A positive score selects an upbeat reply, a negative score selects a calm and supportive reply, and a zero score selects a neutral reply. Each tone has its own pool of replies, stored in a dictionary.
- Your plan states what happens when a message contains words from both lists, and the validation file includes an example of it.

**Why:** Why store the word lists as dictionary keys? What breaks if a word appears in both lists?

### Feature 7: History analyser

*Concepts: reading files and counting (Think Python, Chapter 13).*

- The analyser reads a saved transcript from feature 3. The user chooses the file by name or from a numbered list of files in `history/`.
- It counts the words in the user's turns only.
- It optionally ignores the common words listed in `data/stopwords.txt`.
- It prints the ten most common words and their counts.

**Why:** What about the file format made this easy or hard? What would you change in feature 3 to make it easier?

## 5. Extensions: explore beyond the spec

Your extension is worth up to **10 extra credit points**. It is assessed in your write-up and in the final viva. Marks come from the depth of the extension and how well you explain it, not from the number of things you add. One well-explained extension can earn the full 10 points.

**What you must do:**

1. Choose one extension. It should be your own idea, or a documented variation of one of the ideas below.
2. Write its three spec files in `specs/extensions/NN-your-extension/`, before you build it.
3. Build it, on its own Git branch, and merge it to `main` when it works.
4. Write `EXTENSIONS.md` in the project root. Cover: what the extension does, why you chose it, how you tested it, one result you measured (or "not measured"), what you learned, and what would break or needs work.

**Ideas to start from:**

- Remember the user's name and mood across separate sessions, not only within one.
- A second training text, in a language of your choice, with a comparison of the output.
- A command menu (`/help`, `/history`, `/reset`) that routes input before the rule responder runs.
- Automated tests with the `unittest` module, covering the features above.
- A tokenizer that handles contractions ("don't") and numbers properly, and a measurement of how it changes the output.
- A different string distance for the spell checker, with a measured accuracy on a set of misspelled words you write.
- A small game (for example, guess the next word) that uses the Markov generator to give hints.
- A session summary that uses the history analyser's counts.

If your extension needs a library beyond the standard library, list it in `tech-stack.md` and explain in your plan why you need it.

## 6. The Markov training text

You choose the text that your Markov generator learns from. It must meet these rules:

- It is plain text (`.txt`), saved in `data/`.
- It is either in the public domain (for example, a book from Project Gutenberg) or written by you.
- It is long enough to produce varied output. Check that your bigram map has many keys before you move on.
- You record its title, author, and source URL in `data/SOURCES.md`.
- You do not use copyrighted text, song lyrics, or code copied from another student or the internet.

## 7. Using Git

Git records the history of your project. Each feature goes on its own branch, so you can undo it without losing the others.

- `git init`: starts tracking the project folder. Run it once.
- `git checkout -b <feature-name>`: creates a branch for a feature and switches to it, for example `git checkout -b rule-responder`.
- `git add <files>` then `git commit -m "<message>"`: saves your current work to the branch with a short description.
- `git checkout main` then `git merge <feature-name>`: brings a finished feature into `main`.
- `git log --oneline`: lists the saved commits, so you can see what each feature added.

Your final `git log --oneline` should show one branch merged per feature and one for your extension. Asking the agent to run these commands is fine, as long as you can explain what each one did.

## 8. AI use and rules

AI use is allowed for this project. It is the method we are learning, so the agent will write most of your code. Three rules apply:

- You must be able to explain and defend every part of your submission without AI, in the viva.
- Parts marked `STUDENT WRITES` must be written by you.
- Put a comment at the top of your main file that names any significant help you received, from whom, and which tools you used. Use this template:

```
# CS 212 Final Project: Chat App
# Student: <your name>
# Help received: <who helped, and with what> (or "none")
# Tools used: <for example, Antigravity, and the model it used>
# Extension: <the extension you built>
```

This project is individual work. You may discuss ideas with classmates and help each other find bugs. You must write and submit your own code, and you must not copy code from another student or from the internet.

## 9. Assessment

| Component | Points | When |
|---|---|---|
| Presentation | 10 | Tuesday 8 or Thursday 10 December |
| Code | 10 | Submitted project, due Thursday 10 December |
| Periodic viva | 20 | Friday 27 November, on the features completed by then |
| Final viva, whole project | 50 | Friday 11 December |
| Extension | 10 extra credit | Write-up submitted with the code, defended in the final viva |

The total is 100, plus up to 10 extra credit points for your extension.

## 10. Understanding your project: the tutorial prompt

When your app works, use the prompt below with an AI tool to build an interactive tutorial about your own code. Read your code with the tutorial open. The tutorial walks through each concept your app uses and asks you to predict what the code does when an input changes. Use it to prepare for the viva. You do not need to submit the tutorial.

````
# Prompt: Interactive Tutorial for Understanding a Spec-Driven System

I built a system using spec-driven development. I want a single interactive HTML tutorial that helps me understand the code that was generated for it, including the science, theory, and engineering behind it. I have a computer science background but I'm not an expert in the field this project belongs to. The goal is for me to read the code and understand why it works, not just what it does.

## Step 1: Read the project

Read the specification, the source code, the tests, and any README. Don't write the tutorial yet. Then tell me:

- What the system does, in one paragraph.
- The fields of knowledge it draws on (for example data structures, databases, signal processing, statistics, machine learning, or domain theory). List only the ones the code actually uses.
- For each field, the specific concepts the code depends on, with the file where each one appears.

Wait for me to confirm this list before continuing. I may remove items or add ones you missed.

## Step 2: Ask me questions

Ask one or two at a time. Cover:

- Which parts I understood when I wrote the spec, and which I only accepted from generated code.
- Decisions I made on purpose, and why.
- Any output I can't explain.
- What I tested and what the results were.
- What failed and how I fixed it.

If I say "skip" or "I don't know," note the gap and move on.

## Step 3: Propose an outline

Organize the tutorial around the concepts, not the file layout. Use this order:

1. **How to read this tutorial:** a short orientation.
2. **The problem and the approach:** what the system does and why it's built this way.
3. **One section per core concept:** explain the concept in plain terms, show where the code uses it, give the formula or rule behind it, and work through one example with real values from the project.
4. **Where the code departs from the theory:** shortcuts the generated code takes, and places where a simpler method would have worked.
5. **How to verify it:** the tests, what they check, and the results.
6. **Glossary:** every technical term used, with hover or tap definitions where a term first appears.

Include a sidebar table of contents that links to each section. Wait for my approval before drafting.

## Step 4: Write the tutorial

Produce one HTML file that opens in a browser with no internet connection. Put all CSS and JavaScript inline. Don't load external stylesheets, fonts, scripts, or images.

For each concept section:

- Define each term the first time it appears.
- Show formulas where they clarify the idea, and work through one example by hand.
- Include the relevant code excerpt (the function, or the few lines that implement the idea) in a code block, with the file path above it. Keep each excerpt under about 30 lines.
- Copy code exactly from the source files. Don't paraphrase, simplify, or reformat it.
- After each excerpt, walk through it line by line, explaining what each part does and how it connects to the formula or rule.
- Use only facts from my files, my answers, and well-established general knowledge. When you add general background that isn't specific to this project, say so.
- Don't invent numbers. If something wasn't measured, write "not measured."

**Interactive elements:** add at most one interactive element per concept, and only where it helps the reader test an idea. Good examples:
- A slider or input box that changes a value, such as a document length or a threshold, and shows the resulting computed value.
- A step-through control that applies an algorithm one step at a time and shows the state after each step.

If an interactive element reimplements project logic in JavaScript, label it clearly: "This widget re-implements the rule in JavaScript to illustrate it. The project's code is the source of truth." Don't add interactive elements that look like they run the project's code when they don't.

## Step 5: Add checks

End each concept section with two questions and their answers. Put each answer behind a "Show answer" control that is collapsed by default. Include one question that asks me to predict what the code does when an input changes. That tests whether I understand the mechanism, not just the description.

## Format

- One self-contained HTML file.
- Readable on a phone and a laptop.
- Plain, direct prose.
- No content beyond what the tutorial needs.
````

## 11. Background reading

- **Think Python, 3rd edition** (Allen B. Downey, free online): https://allendowney.github.io/ThinkPython/ . Chapter 12 covers the Markov chain text generator this project uses: https://allendowney.github.io/ThinkPython/chap12.html
- **Spec-driven development, DeepLearning.AI short course** (built with JetBrains): https://learn.deeplearning.ai/courses/spec-driven-development-with-coding-agents/lesson/8bhg0p/introduction
- **Example repository for the spec format:** https://github.com/https-deeplearning-ai/sc-spec-driven-development-files
- **Six-phase spec-driven workflow** (specdriven.ai): https://specdriven.ai/

## 12. Key dates

| Date | Event |
|---|---|
| Tue 24 Nov | Project released. Features 1 to 3 start in class. |
| Fri 27 Nov | Periodic viva (20 points). |
| Tue 8 Dec | Presentations. Last day of classes. |
| Thu 10 Dec | Project due (code, extension write-up). Presentations. |
| Fri 11 Dec | Final viva (50 points). Exam period begins. |

## 13. Submission checklist

- [ ] `specs/constitution/` has `mission.md`, `roadmap.md`, and `tech-stack.md`.
- [ ] `specs/features/` has a folder for each of features 1 to 7, each with `requirements.md`, `plan.md`, and `validation.md`.
- [ ] `specs/extensions/` has a folder for your extension, with its three spec files.
- [ ] `EXTENSIONS.md` is written.
- [ ] The app runs from start to finish, and every feature passes its `validation.md`.
- [ ] `data/` has your training text and `SOURCES.md`, plus the word lists that features 5 to 7 need.
- [ ] The header comment (Section 8) is at the top of your main file.
- [ ] `git log --oneline` shows a branch for each feature and the extension, merged to `main`.
- [ ] Every `STUDENT WRITES` part is written by you, and you can explain every part of the code without AI.
