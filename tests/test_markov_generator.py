"""Unit tests for Feature 2: Markov text generator."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.main import run_chat
from src.markov import (
    DEFAULT_CORPUS_PATH,
    REPLY_WORD_COUNT,
    MarkovGenerator,
    build_successor_map,
    clean_words,
    count_words,
)
from src.responder import EMPTY_REPLY, FALLBACK_REPLY, find_reply


class TestMarkovGenerator(unittest.TestCase):
    def test_corpus_readiness_alice(self) -> None:
        generator = MarkovGenerator.from_file(DEFAULT_CORPUS_PATH)
        self.assertGreater(len(generator.words), 20_000)
        self.assertGreater(len(generator.successor_map), 10_000)

    def test_validation_1_clean_words(self) -> None:
        self.assertEqual(
            clean_words("Hello, Alice! (Curiously) --"),
            ["hello", "alice", "curiously"],
        )

    def test_validation_2_count_words(self) -> None:
        self.assertEqual(count_words(["cat", "sat", "cat"]), {"cat": 2, "sat": 1})

    def test_validation_3_build_successor_map(self) -> None:
        self.assertEqual(
            build_successor_map(["a", "b", "c", "a", "b", "d"]),
            {("a", "b"): ["c", "d"], ("b", "c"): ["a"], ("c", "a"): ["b"]},
        )

    def test_validation_4_seeded_determinism(self) -> None:
        corpus = "the cat sat on the mat and the cat slept"
        gen1 = MarkovGenerator(corpus)
        gen2 = MarkovGenerator(corpus)

        reply1 = gen1.generate_reply("tell me", seed=42)
        reply2 = gen2.generate_reply("tell me", seed=42)

        self.assertIsNotNone(reply1)
        self.assertEqual(reply1, reply2)

    def test_validation_5_user_bigram_start_and_fixed_length(self) -> None:
        corpus = (
            "alice was very tired and she ran away quickly now "
            "the white rabbit hopped past the garden gate today"
        )
        generator = MarkovGenerator(corpus, model_type="bigram")
        reply = generator.generate_reply("alice was happy", seed=7)

        self.assertIsNotNone(reply)
        words = reply.split()
        self.assertEqual(len(words), REPLY_WORD_COUNT)
        self.assertTrue(reply.startswith("alice was "))

    def test_validation_6_early_stop_on_dead_end(self) -> None:
        generator = MarkovGenerator("one two three four")
        reply = generator.generate_reply("one two", seed=1)
        self.assertEqual(reply, "one two three four")

    def test_validation_7_missing_corpus_falls_back_safely(self) -> None:
        generator = MarkovGenerator.from_file(Path("data/does_not_exist.txt"))
        reply = find_reply(
            "Tell me a story",
            fallback_fn=generator.generate_reply,
        )
        self.assertEqual(reply, FALLBACK_REPLY)

    def test_validation_8_rule_priority_over_markov(self) -> None:
        generator = MarkovGenerator.from_file(DEFAULT_CORPUS_PATH, seed=42)
        self.assertEqual(
            find_reply("hello", fallback_fn=generator.generate_reply),
            "Hello! How can I help you today?",
        )

    def test_validation_9_empty_input_preserved(self) -> None:
        generator = MarkovGenerator.from_file(DEFAULT_CORPUS_PATH, seed=42)
        self.assertEqual(
            find_reply("", fallback_fn=generator.generate_reply),
            EMPTY_REPLY,
        )

    def test_validation_10_alice_markov_fallback(self) -> None:
        generator = MarkovGenerator.from_file(DEFAULT_CORPUS_PATH, seed=42)
        reply = find_reply(
            "Tell me about Wonderland",
            fallback_fn=generator.generate_reply,
        )
        self.assertNotEqual(reply, FALLBACK_REPLY)
        self.assertEqual(reply, reply.lower())
        words = reply.split()
        self.assertGreaterEqual(len(words), 1)
        self.assertLessEqual(len(words), REPLY_WORD_COUNT)

    def test_validation_11_bye_exit_preserved(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=["bye"]),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)
        self.assertIn("Bot: Goodbye! Have a great day.", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
