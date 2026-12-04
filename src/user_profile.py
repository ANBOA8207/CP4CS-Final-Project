"""Cross-session user name and mood persistence for Extension 1."""

from collections.abc import Mapping
from dataclasses import dataclass
import json
from pathlib import Path
import re

try:
    from src.mood import NEGATIVE_WORDS, POSITIVE_WORDS, classify_mood, score_mood
    from src.session import ChatSession, extract_user_name
except ModuleNotFoundError:
    from mood import NEGATIVE_WORDS, POSITIVE_WORDS, classify_mood, score_mood
    from session import ChatSession, extract_user_name

DEFAULT_PROFILE_PATH = Path("data/user_profile.json")
VALID_MOODS = ("positive", "negative", "neutral")

IM_NAME_PATTERN = re.compile(
    r"(?:i['’]?m|im|i am)\s+([A-Za-z][A-Za-z'-]*)[!.]*",
    re.IGNORECASE,
)
BARE_NAME_PATTERN = re.compile(r"([A-Za-z][A-Za-z'-]*)[!.]*")


@dataclass
class UserProfile:
    """Saved user identity and last completed session mood."""

    user_name: str | None = None
    last_mood: str | None = None


def normalize_name(name: str) -> str:
    """Capitalize a captured name while preserving hyphenated parts."""
    return "-".join(part.capitalize() for part in name.strip().split("-"))


def load_profile(path: Path | str = DEFAULT_PROFILE_PATH) -> UserProfile:
    """Load UserProfile from JSON at path, recovering safely if missing/corrupt."""
    source = Path(path)
    try:
        raw_text = source.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return UserProfile()

    if not isinstance(data, dict):
        return UserProfile()

    raw_name = data.get("user_name")
    user_name = (
        raw_name.strip()
        if isinstance(raw_name, str) and raw_name.strip()
        else None
    )

    raw_mood = data.get("last_mood")
    last_mood = raw_mood if raw_mood in VALID_MOODS else None

    return UserProfile(user_name=user_name, last_mood=last_mood)


def save_profile(
    profile: UserProfile,
    path: Path | str = DEFAULT_PROFILE_PATH,
) -> Path:
    """Write UserProfile as formatted JSON to path."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "user_name": profile.user_name,
        "last_mood": profile.last_mood,
    }
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return target


def extract_startup_name(
    message: str,
    stopwords: set[str] | None = None,
    positive_words: Mapping[str, int] = POSITIVE_WORDS,
    negative_words: Mapping[str, int] = NEGATIVE_WORDS,
) -> str | None:
    """Extract and capitalize a user's name from startup input."""
    if not isinstance(message, str) or not message.strip():
        return None

    explicit = extract_user_name(message)
    if explicit is not None:
        return normalize_name(explicit)

    blocked = set(positive_words) | set(negative_words)
    if stopwords:
        blocked |= stopwords

    cleaned = message.strip()
    im_match = IM_NAME_PATTERN.fullmatch(cleaned)
    if im_match:
        candidate = im_match.group(1)
        if candidate.lower() in blocked:
            return None
        return normalize_name(candidate)

    bare_match = BARE_NAME_PATTERN.fullmatch(cleaned)
    if bare_match:
        candidate = bare_match.group(1)
        if candidate.lower() in blocked:
            return None
        return normalize_name(candidate)

    return None


def compute_session_mood(session: ChatSession) -> str:
    """Score overall session mood across user turns using Feature 6 scoring."""
    total_score = sum(
        score_mood(text)
        for speaker, text in session.turns
        if speaker == "user"
    )
    return classify_mood(total_score)


def build_startup_lines(profile: UserProfile) -> list[str]:
    """Return startup Bot greeting/prompt lines for the loaded UserProfile."""
    mood_note = (
        f"Last time we chatted, your mood seemed {profile.last_mood}."
        if profile.last_mood in VALID_MOODS
        else ""
    )
    if profile.user_name:
        if mood_note:
            return [f"Bot: Welcome back, {profile.user_name}! {mood_note}"]
        return [f"Bot: Welcome back, {profile.user_name}!"]

    lines: list[str] = []
    if mood_note:
        lines.append(f"Bot: {mood_note}")
    lines.append("Bot: Hi! What is your name?")
    return lines
