# Extension 3: Ghanaian Greetings and Phrases — Requirements

## Overview
Add Ghanaian cultural flavour to the chat app with a dedicated rule table in `src/ghana_rules.py` covering Twi greetings/farewells, Ewe greetings/thanks (with a clearly marked empty section for adding more Ewe phrases), and common Ghanaian chat expressions. Each reply includes its English meaning, works with both Unicode letters (`ɛ`, `ɔ`) and plain ASCII spellings, and is never flagged by the spell checker.

## Functional Requirements

1. **Ghanaian Rule Table (`src/ghana_rules.py`)**
   - Extra rules live in their own `GHANA_RULES` table in `src/ghana_rules.py`, separate from `RULES` in `src/responder.py`.
   - Every rule reply includes both a natural response and its English meaning:
     - **Twi:**
       - `Akwaaba` -> welcome reply with English meaning (`"Welcome!"`).
       - `Maakye` / `Maaha` / `Maadwo` -> good morning / good afternoon / good evening replies with English meanings.
       - `"Ete sen?"` / `"Ɛte sɛn?"` -> replies `"Me ho yɛ! (I am fine!) Thanks for asking."`
       - `"Me ho yɛ"` / `"Me ho ye"` -> friendly acknowledgment noting `"Me ho yɛ"` means `"I am fine"`.
       - `Medaase` -> polite reply noting `"Medaase"` means `"thank you"`.
       - `Yɛbɛhyia` / `Yebehyia` and `Nante yie` -> goodbye replies with English meanings (`"We will meet again / Goodbye!"` and `"Walk well / Safe travels / Goodbye!"`).
     - **Ewe:**
       - `Woezɔ` / `Woezo` -> welcome reply with English meaning (`"Welcome!"`).
       - `Akpe kaka` -> `"Thank you very much!"` reply.
       - `Akpe` -> `"Thank you!"` reply.
       - A clearly marked empty section inside `GHANA_RULES` where the student can add more Ewe phrases.
     - **Ghanaian chat expressions:**
       - `chale`, `eii`, and `how far` -> friendly replies including their English meanings.

2. **Unicode and Plain ASCII Spelling Support**
   - Matching ignores letter case (`re.IGNORECASE`, including uppercase `"ƐTE SƐN"` and `"WOEZƆ"`) and supports both special letters (`ɛ`, `ɔ`) and plain ASCII equivalents (e.g. `"Ɛte sɛn?"` and `"Ete sen?"`, `"Me ho yɛ"` and `"Me ho ye"`, `"Yɛbɛhyia"` and `"Yebehyia"`, `"Woezɔ"` and `"Woezo"`).

3. **Rule Priority & Non-Interference**
   - Existing `RULES` in `src/responder.py` are always checked **before** `GHANA_RULES`, so no existing rule's reply or ordering changes.
   - `is_exit_command()` continues to exit only on `bye` and `goodbye`, preserving Feature 1 behaviour.

4. **Spell Checker Compatibility**
   - Ghanaian words in `GHANA_WORDS` are accepted by `SpellChecker` in `run_chat()` so none of these phrases trigger false spelling suggestions, while real English typos still get flagged.
   - `SpellChecker.check_message()` handles words containing `ɛ`, `ɔ`, and `ŋ` cleanly without raising an error.

5. **Preservation of Features 1–7 & Extensions 1–2**
   - All existing tests and behaviours for Features 1–7 and Extensions 1–2 remain unchanged.
   - All tests use temporary files/directories and never touch real `data/user_profile.json` or `history/`.
