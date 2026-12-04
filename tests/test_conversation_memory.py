"""Unit tests for Feature 3: Conversation memory and saved history."""

from datetime import datetime
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.main import run_chat
from src.responder import find_reply
from src.session import ChatSession, build_history_path


class TestConversationMemory(unittest.TestCase):
    def test_validation_1_turn_storage(self) -> None:
        session = ChatSession()
        session.add_turn("user", "hello")
        session.add_turn("bot", "Hello! How can I help you today?")
        self.assertEqual(
            session.turns,
            [
                ("user", "hello"),
                ("bot", "Hello! How can I help you today?"),
            ],
        )

    def test_validation_2_name_recall_before_name_given(self) -> None:
        self.assertEqual(
            find_reply("what is my name?", user_name=None),
            "You haven't told me your name yet.",
        )

    def test_validation_3_name_capture_and_personalized_greeting(self) -> None:
        session = ChatSession()
        first_msg = "my name is Ada"
        first_reply = find_reply(first_msg, user_name=session.user_name)
        session.add_turn("user", first_msg)
        session.add_turn("bot", first_reply)

        second_reply = find_reply("hello", user_name=session.user_name)
        self.assertEqual(first_reply, "Nice to meet you, Ada.")
        self.assertEqual(second_reply, "Hello, Ada! How can I help you today?")

    def test_validation_4_name_recall_after_name_given(self) -> None:
        session = ChatSession()
        session.add_turn("user", "my name is Ada")
        self.assertEqual(
            find_reply("what is my name?", user_name=session.user_name),
            "Your name is Ada.",
        )

    def test_validation_5_personalized_thanks(self) -> None:
        self.assertEqual(
            find_reply("thank you!", user_name="Ada"),
            "You're welcome, Ada!",
        )

    def test_validation_6_non_personalized_rules_unchanged(self) -> None:
        self.assertEqual(
            find_reply("how are you?", user_name="Ada"),
            "I am doing well, thanks for asking!",
        )

    def test_validation_7_personalized_farewell(self) -> None:
        self.assertEqual(
            find_reply("bye", user_name="Ada"),
            "Goodbye, Ada! Have a great day.",
        )

    def test_validation_8_save_transcript_format(self) -> None:
        session = ChatSession()
        session.add_turn("user", "hello")
        session.add_turn("bot", "Hello! How can I help you today?")

        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "nested" / "transcript.txt"
            saved_path = session.save(target)
            self.assertEqual(saved_path, target)
            self.assertEqual(
                target.read_text(encoding="utf-8"),
                "user: hello\nbot: Hello! How can I help you today?\n",
            )

    def test_validation_9_load_transcript_colons_and_name(self) -> None:
        original = ChatSession()
        original.add_turn("user", "my name is Ada")
        original.add_turn("bot", "Nice to meet you, Ada.")
        original.add_turn("user", "time is 10:30")
        original.add_turn("bot", "I'm not sure how to reply to that yet.")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "session.txt"
            original.save(path)

            loaded = ChatSession().load(path)
            self.assertEqual(loaded.turns, original.turns)
            self.assertEqual(loaded.user_name, "Ada")

    def test_validation_10_build_history_path_format(self) -> None:
        path = build_history_path(
            Path("history"),
            datetime(2026, 12, 1, 14, 30),
        )
        self.assertEqual(path, Path("history/session-2026-12-01-1430.txt"))

    def test_validation_11_run_chat_memory_and_autosave(self) -> None:
        for exit_word in ("bye", "goodbye"):
            with self.subTest(exit_word=exit_word):
                stdout = io.StringIO()
                with (
                    tempfile.TemporaryDirectory() as tmpdir,
                    patch(
                        "builtins.input",
                        side_effect=["my name is Ada", "thanks", exit_word],
                    ),
                    patch("sys.stdout", stdout),
                ):
                    run_chat(history_dir=tmpdir, profile_path=None)
                    output = stdout.getvalue()
                    self.assertIn("Bot: Nice to meet you, Ada.", output)
                    self.assertIn("Bot: You're welcome, Ada!", output)
                    self.assertIn("Bot: Goodbye, Ada! Have a great day.", output)

                    saved_files = list(Path(tmpdir).glob("session-*.txt"))
                    self.assertEqual(len(saved_files), 1)
                    lines = saved_files[0].read_text(encoding="utf-8").splitlines()
                    self.assertEqual(len(lines), 6)
                    self.assertEqual(
                        lines,
                        [
                            "user: my name is Ada",
                            "bot: Nice to meet you, Ada.",
                            "user: thanks",
                            "bot: You're welcome, Ada!",
                            f"user: {exit_word}",
                            "bot: Goodbye, Ada! Have a great day.",
                        ],
                    )

    def test_edge_cases_name_update_newlines_and_load_validation(self) -> None:
        session = ChatSession()
        session.add_turn("user", "my name is Ada")
        session.add_turn("user", "actually\nmy name is Grace")
        self.assertEqual(session.user_name, "Grace")
        self.assertEqual(session.turns[1], ("user", "actually my name is Grace"))

        with self.assertRaises(ValueError):
            session.add_turn("system", "invalid speaker")

        with tempfile.TemporaryDirectory() as tmpdir:
            missing = Path(tmpdir) / "missing.txt"
            with self.assertRaises(FileNotFoundError):
                ChatSession().load(missing)

            malformed = Path(tmpdir) / "malformed.txt"
            malformed.write_text(
                "\nbad line without colon\nother: ignored\nuser: hi\nbot: Hello!\n",
                encoding="utf-8",
            )
            loaded = ChatSession().load(malformed)
            self.assertEqual(loaded.turns, [("user", "hi"), ("bot", "Hello!")])


if __name__ == "__main__":
    unittest.main()
