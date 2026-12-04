"""Unit tests for Feature 1: Rule responder."""

import io
import tempfile
import unittest
from unittest.mock import patch

from src.main import is_exit_command, run_chat
from src.responder import EMPTY_REPLY, FALLBACK_REPLY, RULES, find_reply


class TestRuleResponder(unittest.TestCase):
    def test_rule_table_has_at_least_eight_rules(self) -> None:
        self.assertGreaterEqual(len(RULES), 8)

    def test_empty_and_whitespace_input(self) -> None:
        self.assertEqual(find_reply(""), EMPTY_REPLY)
        self.assertEqual(find_reply("   "), EMPTY_REPLY)
        self.assertEqual(find_reply("\t\n"), EMPTY_REPLY)

    def test_greeting_case_insensitive(self) -> None:
        expected = "Hello! How can I help you today?"
        self.assertEqual(find_reply("hello"), expected)
        self.assertEqual(find_reply("HeLLo there"), expected)
        self.assertEqual(find_reply("HI!"), expected)
        self.assertEqual(find_reply("Hey"), expected)

    def test_name_capture(self) -> None:
        self.assertEqual(find_reply("my name is Ada"), "Nice to meet you, Ada.")
        self.assertEqual(find_reply("MY NAME IS Ada."), "Nice to meet you, Ada.")

    def test_rule_priority_name_beats_greeting(self) -> None:
        self.assertEqual(
            find_reply("Hello, my name is Ada"),
            "Nice to meet you, Ada.",
        )

    def test_bot_identity_and_capabilities(self) -> None:
        self.assertEqual(
            find_reply("who are you?"),
            "I am a CS 212 rule-based chat bot.",
        )
        self.assertEqual(
            find_reply("what is your name?"),
            "I am a CS 212 rule-based chat bot.",
        )
        self.assertEqual(
            find_reply("what can you do?"),
            "I can match patterns to reply to greetings, thanks, "
            "your name, and questions about me.",
        )

    def test_well_being_thanks_help_apology(self) -> None:
        self.assertEqual(
            find_reply("how are you?"),
            "I am doing well, thanks for asking!",
        )
        self.assertEqual(find_reply("thank you!"), "You're welcome!")
        self.assertEqual(find_reply("Thanks"), "You're welcome!")
        self.assertEqual(
            find_reply("help"),
            "Try saying hello, telling me 'my name is ...', "
            "asking who I am, or typing 'bye' to exit.",
        )
        self.assertEqual(find_reply("sorry about that"), "No worries at all!")

    def test_farewell_rules(self) -> None:
        self.assertEqual(find_reply("bye"), "Goodbye! Have a great day.")
        self.assertEqual(find_reply("Goodbye."), "Goodbye! Have a great day.")

    def test_fallback_and_unexpected_characters(self) -> None:
        self.assertEqual(find_reply("Tell me about Neptune"), FALLBACK_REPLY)
        self.assertEqual(find_reply(r".*+?[]()\^$|"), FALLBACK_REPLY)

    def test_is_exit_command(self) -> None:
        self.assertTrue(is_exit_command("bye"))
        self.assertTrue(is_exit_command("BYE!"))
        self.assertTrue(is_exit_command("  goodbye.  "))
        self.assertFalse(is_exit_command("hello"))
        self.assertFalse(is_exit_command(""))
        self.assertFalse(is_exit_command("say goodbye later"))

    def test_run_chat_exits_on_bye_and_goodbye(self) -> None:
        for exit_word in ("bye", "Goodbye."):
            with self.subTest(exit_word=exit_word):
                stdout = io.StringIO()
                with (
                    tempfile.TemporaryDirectory() as tmpdir,
                    patch("builtins.input", side_effect=["hello", exit_word]),
                    patch("sys.stdout", stdout),
                ):
                    run_chat(history_dir=tmpdir, profile_path=None)
                output = stdout.getvalue()
                self.assertIn("Bot: Hello! How can I help you today?", output)
                self.assertIn("Bot: Goodbye! Have a great day.", output)

    def test_run_chat_handles_eof(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=EOFError),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)
        self.assertIn("Chat Bot ready.", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
