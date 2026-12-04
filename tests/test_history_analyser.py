"""Unit tests for Feature 7: History analyser."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.analyser import (
    DEFAULT_STOPWORDS_PATH,
    analyse_transcript,
    count_user_words,
    list_history_files,
    load_stopwords,
    resolve_history_choice,
    run_analyser,
    top_words,
)
from src.main import parse_args
from src.session import ChatSession


class TestHistoryAnalyser(unittest.TestCase):
    def test_validation_1_list_history_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            first = root / "session-2026-12-04-1419.txt"
            second = root / "session-2026-12-04-1429.txt"
            first.write_text("", encoding="utf-8")
            second.write_text("", encoding="utf-8")
            (root / "notes.md").write_text("ignore", encoding="utf-8")

            self.assertEqual(list_history_files(root), [first, second])

    def test_validation_2_resolve_history_choice(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            first = root / "session-2026-12-04-1419.txt"
            second = root / "session-2026-12-04-1429.txt"
            first.write_text("", encoding="utf-8")
            second.write_text("", encoding="utf-8")
            files = [first, second]

            self.assertEqual(resolve_history_choice("2", files, root), second)
            self.assertEqual(
                resolve_history_choice("session-2026-12-04-1419.txt", files, root),
                first,
            )
            self.assertIsNone(resolve_history_choice("99", files, root))
            self.assertIsNone(resolve_history_choice("missing.txt", files, root))

    def test_validation_3_user_turns_only_and_stopwords(self) -> None:
        session = ChatSession()
        session.add_turn("user", "hello rabbit")
        session.add_turn("bot", "Hello! How can I help you today?")
        session.add_turn("user", "rabbit!")
        session.add_turn("bot", "Goodbye! Have a great day.")

        all_counts = count_user_words(session, stopwords=None)
        filtered_counts = count_user_words(session, stopwords={"hello"})

        self.assertEqual(top_words(all_counts), [("rabbit", 2), ("hello", 1)])
        self.assertEqual(top_words(filtered_counts), [("rabbit", 2)])
        self.assertNotIn("today", all_counts)
        self.assertNotIn("goodbye", all_counts)

    def test_validation_4_top_ten_limit_and_tie_breaking(self) -> None:
        session = ChatSession()
        words = (
            ["w01"] * 4
            + ["w02"] * 3
            + ["w03"] * 3
            + ["w04", "w05", "w06", "w07", "w08", "w09", "w10", "w11", "w12"]
        )
        session.add_turn("user", " ".join(words))
        result = top_words(count_user_words(session))

        self.assertEqual(len(result), 10)
        self.assertEqual(
            result,
            [
                ("w01", 4),
                ("w02", 3),
                ("w03", 3),
                ("w04", 1),
                ("w05", 1),
                ("w06", 1),
                ("w07", 1),
                ("w08", 1),
                ("w09", 1),
                ("w10", 1),
            ],
        )

    def test_validation_5_real_stopwords_filtering(self) -> None:
        stopwords = load_stopwords(DEFAULT_STOPWORDS_PATH)
        self.assertEqual(len(stopwords), 1298)
        for word in ("the", "and", "i", "a", "is", "hello", "ran"):
            self.assertIn(word, stopwords)

        with tempfile.TemporaryDirectory() as tmpdir:
            transcript = Path(tmpdir) / "session-2026-12-04-1500.txt"
            session = ChatSession()
            session.add_turn("user", "apple rabbit")
            session.add_turn("bot", "Hello! How can I help you today?")
            session.add_turn("user", "the rabbit jumped and the rabbit carrot")
            session.add_turn("bot", "Goodbye! Have a great day.")
            session.save(transcript)

            result = analyse_transcript(
                transcript,
                stopwords_path=DEFAULT_STOPWORDS_PATH,
                ignore_stopwords=True,
            )
            self.assertEqual(
                result,
                [("rabbit", 3), ("apple", 1), ("carrot", 1), ("jumped", 1)],
            )

    def test_validation_6_empty_history_dir_safe(self) -> None:
        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as tmpdir, patch("sys.stdout", stdout):
            run_analyser(history_dir=tmpdir)
        self.assertIn("No saved transcripts found.", stdout.getvalue())

    def test_validation_7_missing_stopwords_file_safe(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            transcript = Path(tmpdir) / "session.txt"
            session = ChatSession()
            session.add_turn("user", "the rabbit")
            session.save(transcript)

            result = analyse_transcript(
                transcript,
                stopwords_path=Path(tmpdir) / "does_not_exist.txt",
                ignore_stopwords=True,
            )
            self.assertEqual(result, [("rabbit", 1), ("the", 1)])

    def test_validation_8_interactive_run_analyser_all_words(self) -> None:
        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as tmpdir:
            transcript = Path(tmpdir) / "session-2026-12-04-1500.txt"
            session = ChatSession()
            session.add_turn("user", "hello rabbit")
            session.add_turn("bot", "Hello! How can I help you today?")
            session.add_turn("user", "the rabbit ran and the rabbit jumped")
            session.add_turn("bot", "Goodbye! Have a great day.")
            session.save(transcript)

            with (
                patch("builtins.input", side_effect=["1", "n"]),
                patch("sys.stdout", stdout),
            ):
                run_analyser(history_dir=tmpdir)

        output = stdout.getvalue()
        self.assertIn("1. session-2026-12-04-1500.txt", output)
        self.assertIn(
            "Top 10 user words in session-2026-12-04-1500.txt (all words):",
            output,
        )
        self.assertIn(
            "1. rabbit: 3\n2. the: 2\n3. and: 1\n4. hello: 1\n5. jumped: 1\n6. ran: 1",
            output,
        )

    def test_validation_9_parse_args_analyse_flags(self) -> None:
        default_args = parse_args([])
        self.assertIsNone(default_args.analyse)
        self.assertFalse(default_args.include_stopwords)

        analyse_args = parse_args(
            ["--analyse", "session-2026-12-04-1419.txt", "--include-stopwords"]
        )
        self.assertEqual(analyse_args.analyse, "session-2026-12-04-1419.txt")
        self.assertTrue(analyse_args.include_stopwords)


if __name__ == "__main__":
    unittest.main()
