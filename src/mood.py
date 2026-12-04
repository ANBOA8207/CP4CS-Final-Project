"""Mood-based reply selection for Feature 6."""

from collections.abc import Mapping
import random

try:
    from src.markov import clean_words
except ModuleNotFoundError:
    from markov import clean_words

POSITIVE_WORDS: dict[str, int] = {
    "happy": 1,
    "great": 1,
    "good": 1,
    "wonderful": 1,
    "awesome": 1,
    "excellent": 1,
    "fantastic": 1,
    "glad": 1,
    "joy": 1,
    "joyful": 1,
    "excited": 1,
    "amazing": 1,
    "love": 1,
    "loved": 1,
    "nice": 1,
    "fun": 1,
    "cheerful": 1,
    "bright": 1,
    "calm": 1,
    "hopeful": 1,
    "proud": 1,
    "smile": 1,
    "pleased": 1,
    "brilliant": 1,
}

NEGATIVE_WORDS: dict[str, int] = {
    "sad": 1,
    "bad": 1,
    "terrible": 1,
    "awful": 1,
    "horrible": 1,
    "upset": 1,
    "angry": 1,
    "mad": 1,
    "worried": 1,
    "stressed": 1,
    "anxious": 1,
    "tired": 1,
    "lonely": 1,
    "hurt": 1,
    "hate": 1,
    "hated": 1,
    "hard": 1,
    "tough": 1,
    "frustrated": 1,
    "disappointed": 1,
    "unhappy": 1,
    "gloomy": 1,
    "nervous": 1,
    "afraid": 1,
}

MOOD_REPLIES: dict[str, list[str]] = {
    "positive": [
        "That sounds wonderful! I'm glad things are going well.",
        "Love the positive energy! Keep enjoying your day.",
        "Awesome to hear that—you sound upbeat today!",
    ],
    "negative": [
        "I'm sorry things feel heavy right now. Take a breath and go one step at a time.",
        "That sounds tough. Be gentle with yourself today.",
        "I hear you—rough moments pass, and it's okay to slow down.",
    ],
    "neutral": [
        "I hear you. Tell me a bit more about what's on your mind.",
        "Thanks for sharing that. What would you like to talk about next?",
        "Got it. Feel free to keep chatting or ask me anything.",
    ],
}


def score_mood(
    message: str,
    positive_words: Mapping[str, int] = POSITIVE_WORDS,
    negative_words: Mapping[str, int] = NEGATIVE_WORDS,
) -> int:
    """Return net mood score (positive word count minus negative word count)."""
    score = 0
    for word in clean_words(message):
        if word in positive_words:
            score += positive_words[word]
        if word in negative_words:
            score -= negative_words[word]
    return score


def classify_mood(score: int) -> str:
    """Map an integer mood score to 'positive', 'negative', or 'neutral'."""
    if score > 0:
        return "positive"
    if score < 0:
        return "negative"
    return "neutral"


class MoodResponder:
    """Selects a tone-matched reply from mood pools based on message score."""

    def __init__(
        self,
        positive_words: Mapping[str, int] = POSITIVE_WORDS,
        negative_words: Mapping[str, int] = NEGATIVE_WORDS,
        reply_pools: Mapping[str, list[str]] = MOOD_REPLIES,
        seed: int | None = None,
    ) -> None:
        self.positive_words = positive_words
        self.negative_words = negative_words
        self.reply_pools = reply_pools
        self._rng = random.Random(seed)

    def score_message(self, message: str) -> int:
        """Compute the net mood score for message."""
        return score_mood(message, self.positive_words, self.negative_words)

    def get_tone(self, message: str) -> str:
        """Return 'positive', 'negative', or 'neutral' for message."""
        return classify_mood(self.score_message(message))

    def choose_reply(self, message: str, seed: int | None = None) -> str:
        """Pick a reply from the tone pool matching message's mood score."""
        tone = self.get_tone(message)
        rng = random.Random(seed) if seed is not None else self._rng
        return rng.choice(self.reply_pools[tone])
