"""Rule-based responder for Feature 1."""

from collections.abc import Callable
import re

try:
    from src.ghana_rules import find_ghana_reply
except ModuleNotFoundError:
    from ghana_rules import find_ghana_reply

EMPTY_REPLY = "Say something and I will reply."
FALLBACK_REPLY = (
    "I'm not sure how to reply to that yet. "
    "Try saying 'help' or telling me your name."
)

# STUDENT WRITES: rule table data structure
RULES: dict[str, str] = {
    r"\bmy name is ([A-Za-z][A-Za-z'-]*)": "Nice to meet you, {0}.",
    r"\b(bye|goodbye)\b": "Goodbye! Have a great day.",
    r"\b(what is my name|do you know my name|who am i)\b": (
        "You haven't told me your name yet."
    ),
    r"\b(who are you|what are you|what is your name)\b": (
        "I am a CS 212 rule-based chat bot."
    ),
    r"\bwhat can you do\b": (
        "I can match patterns to reply to greetings, thanks, "
        "your name, and questions about me."
    ),
    r"\bhow are you\b": "I am doing well, thanks for asking!",
    r"\b(thanks|thank you)\b": "You're welcome!",
    r"\bhelp\b": (
        "Try saying hello, telling me 'my name is ...', "
        "asking who I am, or typing 'bye' to exit."
    ),
    r"\b(hello|hi|hey)\b": "Hello! How can I help you today?",
    r"\b(sorry|apologize)\b": "No worries at all!",
}

PERSONALIZED_REPLIES: dict[str, str] = {
    "You haven't told me your name yet.": "Your name is {name}.",
    "Hello! How can I help you today?": "Hello, {name}! How can I help you today?",
    "You're welcome!": "You're welcome, {name}!",
    "Goodbye! Have a great day.": "Goodbye, {name}! Have a great day.",
}


# STUDENT WRITES: function that finds the reply for a message
def find_reply(
    message: str,
    fallback_fn: Callable[[str], str | None] | None = None,
    user_name: str | None = None,
) -> str:
    """Return the first matching rule reply for message, or a fallback."""
    if not isinstance(message, str) or not message.strip():
        return EMPTY_REPLY

    for pattern, template in RULES.items():
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            if user_name and template in PERSONALIZED_REPLIES:
                return PERSONALIZED_REPLIES[template].format(name=user_name)
            if match.groups():
                return template.format(*match.groups())
            return template

    ghana_reply = find_ghana_reply(message)
    if ghana_reply is not None:
        return ghana_reply

    if fallback_fn is not None:
        fallback_reply = fallback_fn(message)
        if fallback_reply:
            return fallback_reply

    return FALLBACK_REPLY
