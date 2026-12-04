"""Ghanaian greetings and chat phrases for Extension 3."""

import re

GHANA_RULES: dict[str, str] = {
    # Twi greetings, responses, thanks, and goodbyes
    r"\bakwaaba\b": "Akwaaba! (Welcome!) Glad you are here.",
    r"\bmaakye\b": "Maakye! (Good morning!) Hope your morning is going well.",
    r"\bmaaha\b": "Maaha! (Good afternoon!) Hope your day is going smoothly.",
    r"\bmaadwo\b": "Maadwo! (Good evening!) Wishing you a restful evening.",
    r"\b(?:ɛte sɛn|ete sen)\b": "Me ho yɛ! (I am fine!) Thanks for asking.",
    r"\bme ho (?:yɛ|ye)\b": (
        "That's great to hear! ('Me ho yɛ' means 'I am fine'.)"
    ),
    r"\bmedaase\b": "You're welcome! ('Medaase' means 'thank you'.)",
    r"\b(?:yɛbɛhyia|yebehyia)\b": (
        "Yɛbɛhyia! (We will meet again / Goodbye!) Take care."
    ),
    r"\bnante yie\b": "Nante yie! (Walk well / Safe travels / Goodbye!)",
    # Ewe greetings and thanks
    r"\b(?:woezɔ|woezo)\b": "Woezɔ! (Welcome!) Happy to chat with you.",
    r"\bakpe kaka\b": (
        "Akpe kaka! (Thank you very much!) You're very welcome."
    ),
    r"\bakpe\b": "Akpe! (Thank you!) You're welcome.",
    # STUDENT ADDS MORE EWE PHRASES HERE
    # Add each new entry as: r"\b<ewe phrase>\b": "<Reply with English meaning>",
    # and add its lowercase words to GHANA_WORDS below so SpellChecker accepts them.

    # Ghanaian chat words
    r"\bchale\b": "Chale! (Friend / buddy!) Good to hear from you.",
    r"\beii+\b": "Eii! (Whoa / really?!) Sounds like something surprising happened.",
    r"\bhow far\b": (
        "I'm doing great! ('How far' means 'how are things / what's up?') "
        "How about you?"
    ),
}

GHANA_WORDS: set[str] = {
    "akwaaba",
    "maakye",
    "maaha",
    "maadwo",
    "ɛte",
    "ete",
    "sɛn",
    "sen",
    "me",
    "ho",
    "yɛ",
    "ye",
    "medaase",
    "yɛbɛhyia",
    "yebehyia",
    "nante",
    "yie",
    "woezɔ",
    "woezo",
    "akpe",
    "kaka",
    "chale",
    "eii",
    "how",
    "far",
}


def find_ghana_reply(message: str) -> str | None:
    """Return the first matching Ghanaian phrase reply, or None."""
    if not isinstance(message, str) or not message.strip():
        return None

    for pattern, reply in GHANA_RULES.items():
        if re.search(pattern, message, re.IGNORECASE):
            return reply

    return None
