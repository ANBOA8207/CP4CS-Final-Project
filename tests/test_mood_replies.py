"""Unit tests for Feature 6: Mood-based reply selection."""

import io
import tempfile
import unittest
from unittest.mock import patch

from src.main import run_chat
from src.mood import (
    MOOD_REPLIES,
    NEGATIVE_WORDS,
    POSITIVE_WORDS,
    MoodResponder,
    classify_mood,
    score_mood,
)
from src.responder import EMPTY_REPLY, find_reply


class TestMoodReplies(unittest.TestCase):
    def test_validation_1_word_lists_are_disjoint(self) -> None:
        self.assertTrue(set(POSITIVE_WORDS).isdisjoint(set(NEGATIVE_WORDS)))

    def test_validation_2_positive_message(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "I feel happy and excited!"
        self.assertEqual(score_mood(msg), 2)
        self.assertEqual(classify_mood(2), "positive")
        self.assertEqual(responder.get_tone(msg), "positive")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["positive"])

    def test_validation_3_negative_message(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "Today feels sad and stressed"
        self.assertEqual(score_mood(msg), -2)
        self.assertEqual(classify_mood(-2), "negative")
        self.assertEqual(responder.get_tone(msg), "negative")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["negative"])

    def test_validation_4_neutral_message(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "I read a book about clouds"
        self.assertEqual(score_mood(msg), 0)
        self.assertEqual(classify_mood(0), "neutral")
        self.assertEqual(responder.get_tone(msg), "neutral")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["neutral"])

    def test_validation_5_mixed_positive_wins(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "The day was great and fun, even though I was tired"
        self.assertEqual(score_mood(msg), 1)
        self.assertEqual(responder.get_tone(msg), "positive")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["positive"])

    def test_validation_6_mixed_negative_wins(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "I am glad you came, but I feel sad and worried"
        self.assertEqual(score_mood(msg), -1)
        self.assertEqual(responder.get_tone(msg), "negative")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["negative"])

    def test_validation_7_mixed_equal_tie_neutral(self) -> None:
        responder = MoodResponder(seed=1)
        msg = "I feel happy and sad today"
        self.assertEqual(score_mood(msg), 0)
        self.assertEqual(responder.get_tone(msg), "neutral")
        self.assertIn(responder.choose_reply(msg), MOOD_REPLIES["neutral"])

    def test_validation_8_seeded_determinism(self) -> None:
        responder = MoodResponder()
        r1 = responder.choose_reply("I feel happy", seed=42)
        r2 = responder.choose_reply("I feel happy", seed=42)
        self.assertEqual(r1, r2)
        self.assertIn(r1, MOOD_REPLIES["positive"])

    def test_validation_9_rule_priority_preserved(self) -> None:
        responder = MoodResponder(seed=1)
        self.assertEqual(
            find_reply("", fallback_fn=responder.choose_reply),
            EMPTY_REPLY,
        )
        self.assertEqual(
            find_reply("hello", fallback_fn=responder.choose_reply),
            "Hello! How can I help you today?",
        )
        self.assertEqual(
            find_reply("bye", fallback_fn=responder.choose_reply),
            "Goodbye! Have a great day.",
        )

    def test_validation_10_run_chat_cli_integration(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch(
                "builtins.input",
                side_effect=[
                    "I feel happy and excited",
                    "I feel sad and worried",
                    "hello",
                    "bye",
                ],
            ),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)

        lines = stdout.getvalue().splitlines()
        self.assertIn(
            "Model keys - bigram: 14735, trigram: 22936 (active: trigram)",
            lines[0],
        )
        bot_lines = [line for line in lines if line.startswith("Bot: ")]
        self.assertEqual(len(bot_lines), 4)
        self.assertTrue(
            any(
                bot_lines[0].removeprefix("Bot: ").startswith(r)
                for r in MOOD_REPLIES["positive"]
            )
        )
        self.assertTrue(
            any(
                bot_lines[1].removeprefix("Bot: ").startswith(r)
                for r in MOOD_REPLIES["negative"]
            )
        )
        self.assertEqual(bot_lines[2], "Bot: Hello! How can I help you today?")
        self.assertEqual(bot_lines[3], "Bot: Goodbye! Have a great day.")


if __name__ == "__main__":
    unittest.main()
