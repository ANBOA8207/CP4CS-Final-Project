"""Unit tests for Extension 1: Persistent user name and session mood."""

import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.analyser import load_stopwords
from src.main import run_chat
from src.mood import MOOD_REPLIES
from src.session import ChatSession
from src.user_profile import (
    UserProfile,
    compute_session_mood,
    extract_startup_name,
    load_profile,
    normalize_name,
    save_profile,
)


class TestPersistentUserName(unittest.TestCase):
    def test_validation_1_missing_profile_recovers_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            profile = load_profile(Path(tmpdir) / "missing.json")
        self.assertEqual(profile, UserProfile(user_name=None, last_mood=None))

    def test_validation_2_corrupt_and_invalid_profile_recovers_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)

            corrupt = root / "corrupt.json"
            corrupt.write_text("{bad json", encoding="utf-8")
            self.assertEqual(load_profile(corrupt), UserProfile())

            non_dict = root / "list.json"
            non_dict.write_text("[1, 2]", encoding="utf-8")
            self.assertEqual(load_profile(non_dict), UserProfile())

            invalid_mood = root / "invalid_mood.json"
            invalid_mood.write_text(
                '{"user_name": "Angel", "last_mood": "angry"}',
                encoding="utf-8",
            )
            self.assertEqual(
                load_profile(invalid_mood),
                UserProfile(user_name="Angel", last_mood=None),
            )

    def test_validation_3_and_4_cross_session_name_and_mood(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            profile_path = root / "user_profile.json"
            history_dir = root / "history"

            # Session 1: no saved profile -> bare name "angel", greeting, happy mood, bye
            out1 = io.StringIO()
            with (
                patch(
                    "builtins.input",
                    side_effect=["angel", "hello", "I feel happy and excited", "bye"],
                ),
                patch("sys.stdout", out1),
            ):
                run_chat(history_dir=history_dir, profile_path=profile_path)

            text1 = out1.getvalue()
            self.assertIn("Bot: Hi! What is your name?", text1)
            self.assertIn("Bot: Nice to meet you, Angel.", text1)
            self.assertIn("Bot: Hello, Angel! How can I help you today?", text1)
            self.assertIn("Bot: Goodbye, Angel! Have a great day.", text1)

            saved_data = json.loads(profile_path.read_text(encoding="utf-8"))
            self.assertEqual(
                saved_data,
                {"user_name": "Angel", "last_mood": "positive"},
            )

            # Session 2: saved profile -> returning greeting + mood, thanks, sad mood, bye
            out2 = io.StringIO()
            with (
                patch(
                    "builtins.input",
                    side_effect=["thanks", "I feel sad and worried", "bye"],
                ),
                patch("sys.stdout", out2),
            ):
                run_chat(history_dir=history_dir, profile_path=profile_path)

            text2 = out2.getvalue()
            self.assertIn(
                "Bot: Welcome back, Angel! "
                "Last time we chatted, your mood seemed positive.",
                text2,
            )
            self.assertNotIn("Bot: Hi! What is your name?", text2)
            self.assertIn("Bot: You're welcome, Angel!", text2)
            self.assertIn("Bot: Goodbye, Angel! Have a great day.", text2)

            updated_data = json.loads(profile_path.read_text(encoding="utf-8"))
            self.assertEqual(
                updated_data,
                {"user_name": "Angel", "last_mood": "negative"},
            )

    def test_validation_5_startup_name_variants_and_capitalization(self) -> None:
        self.assertEqual(normalize_name("angel"), "Angel")
        self.assertEqual(normalize_name("anne-marie"), "Anne-Marie")

        for user_msg, expected_name in (
            ("I'm angel", "Angel"),
            ("my name is ada", "Ada"),
        ):
            with self.subTest(user_msg=user_msg):
                with tempfile.TemporaryDirectory() as tmpdir:
                    root = Path(tmpdir)
                    profile_path = root / "user_profile.json"
                    out = io.StringIO()
                    with (
                        patch("builtins.input", side_effect=[user_msg, "bye"]),
                        patch("sys.stdout", out),
                    ):
                        run_chat(history_dir=root, profile_path=profile_path)

                    self.assertIn(
                        f"Bot: Nice to meet you, {expected_name}.",
                        out.getvalue(),
                    )
                    self.assertEqual(
                        load_profile(profile_path).user_name,
                        expected_name,
                    )

    def test_validation_6_bare_stopwords_mood_words_and_rules_rejected(self) -> None:
        stopwords = load_stopwords()
        for rejected in ("ok", "yes", "tired", "happy"):
            self.assertIsNone(extract_startup_name(rejected, stopwords=stopwords))

        for first_line in ("ok", "yes", "tired", "hello"):
            with self.subTest(first_line=first_line):
                with tempfile.TemporaryDirectory() as tmpdir:
                    root = Path(tmpdir)
                    profile_path = root / "user_profile.json"
                    out = io.StringIO()
                    with (
                        patch("builtins.input", side_effect=[first_line, "bye"]),
                        patch("sys.stdout", out),
                    ):
                        run_chat(history_dir=root, profile_path=profile_path)

                    profile = load_profile(profile_path)
                    self.assertIsNone(profile.user_name)
                    if first_line == "tired":
                        self.assertEqual(profile.last_mood, "negative")
                    elif first_line == "hello":
                        self.assertIn(
                            "Bot: Hello! How can I help you today?",
                            out.getvalue(),
                        )
                        self.assertEqual(profile.last_mood, "neutral")

    def test_validation_7_compute_session_mood_user_turns_only(self) -> None:
        session = ChatSession()
        session.add_turn("user", "I feel happy and excited")
        session.add_turn("bot", "sad terrible awful")
        session.add_turn("user", "I feel tired")
        self.assertEqual(compute_session_mood(session), "positive")

        tied = ChatSession()
        tied.add_turn("user", "happy")
        tied.add_turn("user", "sad")
        self.assertEqual(compute_session_mood(tied), "neutral")

        neg = ChatSession()
        neg.add_turn("user", "worried")
        self.assertEqual(compute_session_mood(neg), "negative")

    def test_validation_8_mid_session_im_tired_does_not_overwrite_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            profile_path = root / "user_profile.json"
            save_profile(UserProfile(user_name="Angel", last_mood="neutral"), profile_path)

            out = io.StringIO()
            with (
                patch("builtins.input", side_effect=["I'm tired", "bye"]),
                patch("sys.stdout", out),
            ):
                run_chat(history_dir=root, profile_path=profile_path)

            profile = load_profile(profile_path)
            self.assertEqual(profile.user_name, "Angel")
            self.assertEqual(profile.last_mood, "negative")
            bot_lines = [
                line.removeprefix("Bot: ")
                for line in out.getvalue().splitlines()
                if line.startswith("Bot: ")
            ]
            # bot_lines[0] is returning greeting; bot_lines[1] is reply to "I'm tired"
            self.assertTrue(
                any(bot_lines[1].startswith(r) for r in MOOD_REPLIES["negative"])
            )


if __name__ == "__main__":
    unittest.main()
