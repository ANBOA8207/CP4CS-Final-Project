# Extensions

## Extension 1: `01-persistent-user-name`

### What it does
Asks for the user's name on startup when none is saved (supporting bare names like `"Angel"`, `"I'm Angel"`, and `"my name is Ada"` while keeping rules first and rejecting stopwords/mood words as bare names), greets returning users by name, and saves both the capitalized name and the overall mood (`positive`, `negative`, or `neutral` using Feature 6 scoring) of the last completed session to `data/user_profile.json` so the next session mentions it at startup.

### Why I chose it
Remembering the user's name and last mood across separate runs makes the chat app feel continuous instead of forgetting everything as soon as the program exits, while staying simple enough to implement with Python's standard library `json` module.

### How I tested it
Added automated `unittest` cases in `tests/test_persistent_user_name.py` using `tempfile.TemporaryDirectory` (never touching the real `data/user_profile.json` or `history/`) covering missing/corrupt JSON recovery, two-session name and mood persistence, bare/`I'm`/`my name is` capitalization, bare-word filtering (`"ok"`, `"yes"`, `"tired"`, `"hello"`), user-turns-only mood scoring, and mid-session `"I'm tired"`, plus ran the two-session verification script from `specs/extensions/01-persistent-user-name/validation.md`.

### One result I measured
- Saved JSON profile (`{"user_name": "Angel", "last_mood": "positive"}`) size on disk: **54 bytes**.
- Automated suite at completion: **81/81** tests passed (`7/7` in `tests/test_persistent_user_name.py`).

### What I learned
I learned how to make a program remember things between runs by saving a small JSON file. The hard part was loading it safely because if the file is missing or damaged, the program must not crash, so load_profile() catches the errors and starts with an empty profile. I also learned that a word like "ok" should not be saved as a name, so I check each possible name against the stopwords and mood words first. I had to call my file user_profile.py because Python already has a module called profile.

### What would break or needs work
- **Corrupt or hand-edited files:** Invalid JSON syntax, non-dictionary roots (e.g. `[]`), or invalid types/mood values can break naive loaders; `load_profile()` catches `(OSError, UnicodeDecodeError, json.JSONDecodeError)` and validates `user_name` and `last_mood`, falling back to `None`.
- **Single-user file:** One shared `data/user_profile.json` assumes one user per workspace; a second person using the same folder will be greeted with the prior user's name until they say `"my name is <NewName>"`.
- **Bare-word ambiguity at startup:** Any single alphabetic word not in `RULES`, `data/stopwords.txt`, `POSITIVE_WORDS`, or `NEGATIVE_WORDS` (such as an uncommon noun or typo) would still be treated as a bare name at the startup prompt, while real names that happen to be stopwords or mood words (such as `"Joy"` or `"May"`) require `"my name is Joy"`.
- **Word-by-word mood carryover:** Because Feature 6 scoring ignores negation (e.g. `"I am not happy"` scores positive), an inaccurate turn score carries into `last_mood` on the next startup.

---

## Extension 2: `02-colours-and-commands`

### What it does
Styles the `"You: "` prompt, `"Bot:"` label, and bot reply text in distinct ANSI terminal colours when running in an interactive terminal (automatically switching colours off when output is piped, redirected, in tests, or when `NO_COLOR` is set), and adds a pre-rule slash-command menu (`/help`, `/clear`, `/history`, and unknown `/command` feedback) that ignores slashes inside normal sentences and does not record commands into `ChatSession` turns, `user_name`, or mood.

### Why I chose it
Terminal colours make conversations much easier to scan visually, and slash commands let the user inspect session history or clear the screen without polluting the chat transcript or triggering Markov/rule replies.

### How I tested it
Added automated `unittest` cases in `tests/test_colours_and_commands.py` using `tempfile.TemporaryDirectory` and captured `io.StringIO` stdout covering TTY vs. `NO_COLOR` vs. non-TTY detection, ANSI vs. plain formatting, standalone `/command` parsing vs. slash-containing normal sentences, `/help`/`/clear`/`/history`/unknown commands with zero session side effects, commands before the startup name prompt, and non-TTY escape-code checks, plus ran the verification script in `specs/extensions/02-colours-and-commands/validation.md`.

### One result I measured
- **4** slash-command paths tested (`/help`, `/history`, `/clear`, and unknown `/oops`) plus **4** slash-containing normal sentences (`"tea/coffee"`, `"use /help"`, `"/path/to/file is bad"`, `"/ is a slash"`) verified to pass through to chat.
- **0** ANSI escape codes (`ANSI escape count: 0`) in captured non-TTY / piped output, with **88/88** tests passing (`7/7` in `tests/test_colours_and_commands.py`).

### What I learned
I learned that colours in the terminal are just special ANSI codes added to the text. They must be switched off when the output is not a real terminal (isatty) or when NO_COLOR is set otherwise tests and saved files fill up with strange characters. I also learned that slash commands like /help must be checked before the rules and must match the whole message; so a sentence like "I want tea/coffee" is still treated as normal chat.

### What would break or needs work
- **Terminals without ANSI colour support:** Very old terminals or Windows `cmd.exe` without virtual-terminal processing may display raw `[36m` characters even when `isatty()` is `True`; setting `NO_COLOR=1` forces plain text.
- **Colour contrast on light backgrounds:** Yellow reply text (`\x1b[33m`) can have lower contrast on bright white terminal themes; `NO_COLOR=1` or adjusting the ANSI constant in `src/cli_ui.py` resolves this.
- **Commands with arguments:** Because `parse_slash_command()` matches standalone `/command` tokens to avoid false positives on paths or sentences, a command typed with trailing words (like `"/help please"`) falls through to normal chat rather than running `/help`.

---

## Extension 3: `03-ghana-flavour`

### What it does
Adds a dedicated Ghanaian rule table (`GHANA_RULES` in `src/ghana_rules.py`) for Twi greetings/responses/farewells (`Akwaaba`, `Maakye`, `Maaha`, `Maadwo`, `Ɛte sɛn?`, `Me ho yɛ`, `Medaase`, `Yɛbɛhyia`, `Nante yie`), Ewe greetings/thanks (`Woezɔ`, `Akpe`, `Akpe kaka`, plus an empty `# STUDENT ADDS MORE EWE PHRASES HERE` section), and Ghanaian chat phrases (`chale`, `eii`, `how far`), each returning a reply with its English meaning. Rules match both Unicode (`ɛ`, `ɔ`) and plain ASCII spellings, are checked after existing `RULES`, and are registered with `SpellChecker` via `GHANA_WORDS` so they are never flagged as typos.

### Why I chose it
Adding Ghanaian languages and everyday expressions personalizes the bot to our local context and demonstrates how Unicode UTF-8 regex rules and spell-checker whitelists can extend a rule engine without breaking existing English rules.

### How I tested it
Added automated `unittest` cases in `tests/test_ghana_flavour.py` covering all Twi, Ewe, and Ghanaian chat phrases in Unicode and ASCII forms, uppercase `re.IGNORECASE` matching (`"ƐTE SƐN"`, `"WOEZƆ"`), `SpellChecker` handling of `ɛ`, `ɔ`, and `ŋ`, `Akpe kaka` priority over `Akpe`, existing `RULES` precedence, zero false spelling suggestions, and `run_chat()` integration, plus ran the verification script in `specs/extensions/03-ghana-flavour/validation.md`.

### One result I measured
- **15** rules in `GHANA_RULES` and **25** words in `GHANA_WORDS`.
- **0** false spelling suggestions (`Spelling suggestions count: 0` in the verification script), with **97/97** unit tests passing (`9/9` in `tests/test_ghana_flavour.py`).

### What I learned
I learned that the order of rules matters. "Akpe kaka" has to come before "Akpe", or the shorter pattern would catch it first. I also learned to match both the special letters (ɛ and ɔ) and the plain keyboard letters (e and o), because many people type without the special ones. I added the Ghanaian words to the spell checker so they are not marked as mistakes and this extension mattered to me because it brought my own Ewe and Twi into the project.

### What would break or needs work
- **Unlisted spelling variants or missing diacritics:** Alternate regional spellings not listed in `GHANA_RULES` or `GHANA_WORDS` will fall through to Markov/mood replies or trigger a spelling suggestion.
- **Multi-phrase messages:** As with `RULES`, `GHANA_RULES` returns the first matching rule in insertion order, and if a message contains both an English `RULES` match and a Ghanaian phrase (e.g. `"Hello, akwaaba"`), the English `RULES` match wins first.
- **Terminal font / input encoding:** Python 3 handles `ɛ`, `ɔ`, and `ŋ` natively in UTF-8, though a misconfigured non-UTF-8 terminal locale could fail to display or read those characters from keyboard input.
