"""Unit tests for Extension 2: Terminal colours and slash command menu."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.cli_ui import (
    BOT_LABEL_COLOR,
    BOT_TEXT_COLOR,
    USER_LABEL_COLOR,
    format_bot_line,
    format_prompt,
    parse_slash_command,
    should_use_color,
)
from src.main import run_chat
from src.user_profile import load_profile


class _FakeTTYStream:
    def isatty(self) -> bool:
        return True


class TestColoursAndCommands(unittest.TestCase):
    def test_validation_1_should_use_color(self) -> None:
        tty = _FakeTTYStream()
        self.assertTrue(should_use_color(stream=tty, environ={}))
        self.assertFalse(should_use_color(stream=tty, environ={"NO_COLOR": "1"}))
        self.assertFalse(should_use_color(stream=io.StringIO(), environ={}))

    def test_validation_2_ansi_formatting_vs_plain(self) -> None:
        coloured_prompt = format_prompt(True)
        coloured_bot = format_bot_line("Hello!", True)
        self.assertIn(USER_LABEL_COLOR, coloured_prompt)
        self.assertIn(BOT_LABEL_COLOR, coloured_bot)
        self.assertIn(BOT_TEXT_COLOR, coloured_bot)
        self.assertNotEqual(USER_LABEL_COLOR, BOT_LABEL_COLOR)
        self.assertNotEqual(BOT_LABEL_COLOR, BOT_TEXT_COLOR)

        self.assertEqual(format_prompt(False), "You: ")
        self.assertEqual(format_bot_line("Hello!", False), "Bot: Hello!")
        self.assertNotIn("\x1b", format_prompt(False))
        self.assertNotIn("\x1b", format_bot_line("Hello!", False))

    def test_validation_3_parse_slash_command_no_false_positives(self) -> None:
        self.assertEqual(parse_slash_command("/help"), "help")
        self.assertEqual(parse_slash_command("  /CLEAR "), "clear")
        self.assertEqual(parse_slash_command("/history"), "history")
        self.assertEqual(parse_slash_command("/foo"), "foo")

        for sentence in (
            "tea/coffee",
            "use /help",
            "/path/to/file is bad",
            "/ is a slash",
        ):
            self.assertIsNone(parse_slash_command(sentence))

    def test_validation_4_commands_and_zero_session_side_effects(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch(
                "builtins.input",
                side_effect=[
                    "/help",
                    "/history",
                    "hello",
                    "/history",
                    "/clear",
                    "/unknown",
                    "bye",
                ],
            ),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)

            output = stdout.getvalue()
            self.assertIn("Available commands:", output)
            self.assertIn("No turns in this session yet.", output)
            self.assertIn(
                "1. user: hello\n2. bot: Hello! How can I help you today?",
                output,
            )
            self.assertIn("Screen cleared.", output)
            self.assertIn(
                "Unknown command '/unknown'. Type /help to see available commands.",
                output,
            )

            saved_files = list(Path(tmpdir).glob("session-*.txt"))
            self.assertEqual(len(saved_files), 1)
            lines = saved_files[0].read_text(encoding="utf-8").splitlines()
            self.assertEqual(
                lines,
                [
                    "user: hello",
                    "bot: Hello! How can I help you today?",
                    "user: bye",
                    "bot: Goodbye! Have a great day.",
                ],
            )

    def test_validation_5_command_before_startup_name_prompt(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=["/help", "angel", "bye"]),
            patch("sys.stdout", stdout),
        ):
            profile_path = Path(tmpdir) / "user_profile.json"
            run_chat(history_dir=tmpdir, profile_path=profile_path)

            output = stdout.getvalue()
            self.assertIn("Bot: Hi! What is your name?", output)
            self.assertIn("Available commands:", output)
            self.assertIn("Bot: Nice to meet you, Angel.", output)
            self.assertEqual(load_profile(profile_path).user_name, "Angel")

    def test_validation_6_normal_sentence_with_slash_runs_chat(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=["tea/coffee", "bye"]),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)
            saved_files = list(Path(tmpdir).glob("session-*.txt"))
            self.assertEqual(len(saved_files), 1)
            text = saved_files[0].read_text(encoding="utf-8")
            self.assertIn("user: tea/coffee\n", text)

    def test_validation_7_non_tty_output_contains_zero_escape_codes(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch(
                "builtins.input",
                side_effect=[
                    "angel",
                    "/help",
                    "hello",
                    "/history",
                    "/clear",
                    "/oops",
                    "bye",
                ],
            ),
            patch("sys.stdout", stdout),
        ):
            profile_path = Path(tmpdir) / "user_profile.json"
            run_chat(history_dir=tmpdir, profile_path=profile_path)

        output = stdout.getvalue()
        self.assertEqual(output.count("\x1b"), 0)
        self.assertIn("Bot: Nice to meet you, Angel.", output)
        self.assertIn("Bot: Hello, Angel! How can I help you today?", output)


if __name__ == "__main__":
    unittest.main()
