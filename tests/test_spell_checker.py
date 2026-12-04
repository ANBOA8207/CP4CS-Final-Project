"""Unit tests for Feature 5: Spell checker."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.main import run_chat
from src.spellcheck import (
    DEFAULT_WORDS_PATH,
    SpellChecker,
    format_suggestions,
    is_known_word,
    load_word_list,
)


class TestSpellChecker(unittest.TestCase):
    def test_validation_1_load_word_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "words.txt"
            path.write_text("Apple\n\n  banana \n", encoding="utf-8")
            words = load_word_list(path)
        self.assertIsInstance(words, set)
        self.assertEqual(words, {"apple", "banana"})

    def test_validation_2_missing_word_list_returns_empty_set(self) -> None:
        self.assertEqual(load_word_list(Path("data/does_not_exist.txt")), set())

    def test_validation_3_is_known_word(self) -> None:
        known = {"apple", "banana"}
        self.assertTrue(is_known_word("Apple", known))
        self.assertTrue(is_known_word("  banana ", known))
        self.assertFalse(is_known_word("aple", known))
        self.assertFalse(is_known_word("", known))

    def test_validation_4_check_message_punctuation_and_numbers(self) -> None:
        checker = SpellChecker({"hello", "world", "python"})
        self.assertEqual(
            checker.check_message("Helloo, wrld! 123"),
            [("helloo", "hello"), ("wrld", "world")],
        )

    def test_validation_5_deduplicates_repeated_typos(self) -> None:
        checker = SpellChecker({"hello", "world"})
        self.assertEqual(
            checker.check_message("helloo helloo"),
            [("helloo", "hello")],
        )

    def test_validation_6_length_pruning_and_cutoff(self) -> None:
        checker = SpellChecker({"cat", "hippopotamus"})
        self.assertIsNone(checker.suggest_word("zzzzqqqq"))
        # "catsup" (len 6) is more than 2 chars away from both "cat" (3) and "hippopotamus" (12)
        self.assertIsNone(checker.suggest_word("catsup"))

    def test_validation_7_format_suggestions(self) -> None:
        self.assertIsNone(format_suggestions([]))
        self.assertEqual(
            format_suggestions([("helloo", "hello")]),
            "Spelling suggestion: 'helloo' -> 'hello'",
        )
        self.assertEqual(
            format_suggestions([("helloo", "hello"), ("wrld", "world")]),
            "Spelling suggestions: 'helloo' -> 'hello', 'wrld' -> 'world'",
        )

    def test_validation_8_real_words_txt_readiness_and_suggestions(self) -> None:
        checker = SpellChecker.from_file(DEFAULT_WORDS_PATH)
        self.assertEqual(len(checker.known_words), 370105)
        for known in ("hello", "a", "i", "wonderland"):
            self.assertTrue(is_known_word(known, checker.known_words))

        for typo, expected in (
            ("helloo", "hello"),
            ("wondrland", "wonderland"),
            ("rabitt", "rabbit"),
        ):
            self.assertFalse(is_known_word(typo, checker.known_words))
            self.assertEqual(checker.suggest_word(typo), expected)

    def test_validation_9_run_chat_cli_integration(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=["wondrland rabitt", "hello", "bye"]),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)
        output = stdout.getvalue()
        self.assertIn(
            "Model keys - bigram: 14735, trigram: 22936 (active: trigram)",
            output,
        )
        self.assertIn(
            "Spelling suggestions: 'wondrland' -> 'wonderland', 'rabitt' -> 'rabbit'",
            output,
        )
        self.assertEqual(output.count("Spelling suggestion"), 1)
        self.assertIn("Bot: Hello! How can I help you today?", output)
        self.assertIn("Bot: Goodbye! Have a great day.", output)


if __name__ == "__main__":
    unittest.main()
