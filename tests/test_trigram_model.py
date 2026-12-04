"""Unit tests for Feature 4: Trigram model."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.main import parse_args, run_chat
from src.markov import (
    DEFAULT_CORPUS_PATH,
    REPLY_WORD_COUNT,
    MarkovGenerator,
    build_trigram_map,
)
from src.responder import FALLBACK_REPLY, find_reply


class TestTrigramModel(unittest.TestCase):
    def test_validation_1_build_trigram_map(self) -> None:
        words = ["a", "b", "c", "d", "a", "b", "c", "e"]
        self.assertEqual(
            build_trigram_map(words),
            {
                ("a", "b", "c"): ["d", "e"],
                ("b", "c", "d"): ["a"],
                ("c", "d", "a"): ["b"],
                ("d", "a", "b"): ["c"],
            },
        )

    def test_validation_2_model_setting_and_validation(self) -> None:
        corpus = "a b c d e"
        trigram_gen = MarkovGenerator(corpus, model_type="trigram")
        bigram_gen = MarkovGenerator(corpus, model_type="bigram")

        trigram_reply = trigram_gen.generate_reply("a b c", seed=1)
        bigram_reply = bigram_gen.generate_reply("a b", seed=1)

        self.assertIsInstance(trigram_reply, str)
        self.assertIsInstance(bigram_reply, str)
        self.assertLessEqual(len(trigram_reply.split()), REPLY_WORD_COUNT)
        self.assertLessEqual(len(bigram_reply.split()), REPLY_WORD_COUNT)

        with self.assertRaises(ValueError):
            MarkovGenerator(corpus, model_type="quadgram")

    def test_validation_3_user_trigram_start_priority(self) -> None:
        generator = MarkovGenerator("x a b c d e f", model_type="trigram")
        reply = generator.generate_reply("a b c", word_count=6, seed=1)
        self.assertEqual(reply, "a b c d e f")

    def test_validation_4_trigram_to_bigram_fallback_and_resume(self) -> None:
        generator = MarkovGenerator("a b c d e c d", model_type="trigram")
        reply = generator.generate_reply("a b c", word_count=9, seed=1)
        self.assertEqual(reply, "a b c d e c d e c")

    def test_validation_5_early_stop_when_both_models_exhausted(self) -> None:
        generator = MarkovGenerator("one two three four", model_type="trigram")
        reply = generator.generate_reply("one two three", seed=1)
        self.assertEqual(reply, "one two three four")

    def test_validation_6_seeded_determinism_trigram(self) -> None:
        corpus = (
            "the white rabbit ran past the queen and "
            "the white rabbit looked back"
        )
        gen1 = MarkovGenerator(corpus, model_type="trigram")
        gen2 = MarkovGenerator(corpus, model_type="trigram")

        reply1 = gen1.generate_reply("tell me", seed=42)
        reply2 = gen2.generate_reply("tell me", seed=42)
        self.assertIsNotNone(reply1)
        self.assertEqual(reply1, reply2)

    def test_validation_7_alice_key_counts(self) -> None:
        generator = MarkovGenerator.from_file(DEFAULT_CORPUS_PATH)
        self.assertEqual(len(generator.successor_map), 14735)
        self.assertEqual(len(generator.trigram_map), 22936)
        self.assertGreater(
            len(generator.trigram_map),
            len(generator.successor_map),
        )

    def test_validation_8_missing_corpus_trigram_fallback(self) -> None:
        generator = MarkovGenerator.from_file(
            Path("data/does_not_exist.txt"),
            model_type="trigram",
        )
        self.assertEqual(
            find_reply("Tell me a story", fallback_fn=generator.generate_reply),
            FALLBACK_REPLY,
        )

    def test_validation_9_startup_output_and_rule_wording(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch("builtins.input", side_effect=["hello", "bye"]),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)
        output = stdout.getvalue()
        self.assertIn(
            "Model keys - bigram: 14735, trigram: 22936 (active: trigram)",
            output,
        )
        self.assertIn("Bot: Hello! How can I help you today?", output)
        self.assertIn("Bot: Goodbye! Have a great day.", output)

    def test_parse_args_model_flag(self) -> None:
        self.assertEqual(parse_args([]).model, "trigram")
        self.assertEqual(parse_args(["--model", "bigram"]).model, "bigram")
        self.assertEqual(parse_args(["--model", "trigram"]).model, "trigram")


if __name__ == "__main__":
    unittest.main()
