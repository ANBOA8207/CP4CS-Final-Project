"""Unit tests for Extension 3: Ghanaian greetings and phrases."""

import io
import tempfile
import unittest
from unittest.mock import patch

from src.ghana_rules import GHANA_RULES, GHANA_WORDS, find_ghana_reply
from src.main import is_exit_command, run_chat
from src.responder import find_reply
from src.spellcheck import SpellChecker


class TestGhanaFlavour(unittest.TestCase):
    def test_validation_1_twi_welcome_and_time_greetings(self) -> None:
        self.assertIn("Welcome!", find_ghana_reply("Akwaaba") or "")
        self.assertIn("Good morning!", find_ghana_reply("Maakye") or "")
        self.assertIn("Good afternoon!", find_ghana_reply("Maaha") or "")
        self.assertIn("Good evening!", find_ghana_reply("Maadwo") or "")

    def test_validation_2_twi_how_are_you_unicode_and_ascii(self) -> None:
        for query in ("Ɛte sɛn?", "Ete sen?"):
            reply = find_ghana_reply(query)
            self.assertIsNotNone(reply)
            self.assertIn("Me ho yɛ", reply)
            self.assertIn("I am fine", reply)

        for response in ("Me ho yɛ", "Me ho ye"):
            reply = find_ghana_reply(response)
            self.assertIsNotNone(reply)
            self.assertIn("I am fine", reply)

    def test_validation_3_twi_thanks_and_goodbyes(self) -> None:
        medaase = find_ghana_reply("Medaase")
        self.assertIsNotNone(medaase)
        self.assertIn("thank you", medaase.lower())

        for bye_phrase in ("Yɛbɛhyia", "Yebehyia", "Nante yie"):
            reply = find_ghana_reply(bye_phrase)
            self.assertIsNotNone(reply)
            self.assertIn("Goodbye", reply)
            self.assertFalse(is_exit_command(bye_phrase))

    def test_validation_4_ewe_greetings_and_thanks_priority(self) -> None:
        for woezo in ("Woezɔ", "Woezo"):
            reply = find_ghana_reply(woezo)
            self.assertIsNotNone(reply)
            self.assertIn("Welcome!", reply)

        akpe = find_ghana_reply("Akpe")
        akpe_kaka = find_ghana_reply("Akpe kaka")
        self.assertIsNotNone(akpe)
        self.assertIsNotNone(akpe_kaka)
        self.assertIn("Thank you!", akpe)
        self.assertIn("Thank you very much!", akpe_kaka)

    def test_validation_5_ghanaian_chat_words(self) -> None:
        self.assertIn("Friend", find_ghana_reply("chale") or "")
        self.assertIn("Whoa", find_ghana_reply("eii") or "")
        self.assertIn("what's up", find_ghana_reply("how far") or "")

    def test_validation_6_uppercase_unicode_and_spellchecker_special_chars(self) -> None:
        self.assertIn("Me ho yɛ", find_ghana_reply("ƐTE SƐN") or "")
        self.assertIn("Welcome!", find_ghana_reply("WOEZƆ") or "")

        checker = SpellChecker.from_file(extra_words=GHANA_WORDS)
        result = checker.check_message("Ɛte sɛn Woezɔ ŋ")
        self.assertIsInstance(result, list)

    def test_validation_7_spell_checker_ignores_ghana_words_keeps_typos(self) -> None:
        checker = SpellChecker.from_file(extra_words=GHANA_WORDS)
        phrases = [
            "Akwaaba Maakye Maaha Maadwo",
            "Ɛte sɛn Ete sen Me ho yɛ Me ho ye",
            "Medaase Yɛbɛhyia Yebehyia Nante yie",
            "Woezɔ Woezo Akpe Akpe kaka",
            "chale eii how far",
        ]
        for phrase in phrases:
            self.assertEqual(checker.check_message(phrase), [])

        self.assertEqual(
            checker.check_message("wondrland"),
            [("wondrland", "wonderland")],
        )

    def test_validation_8_existing_rules_priority_unchanged(self) -> None:
        self.assertEqual(
            find_reply("hello"),
            "Hello! How can I help you today?",
        )
        self.assertEqual(
            find_reply("Hello, akwaaba"),
            "Hello! How can I help you today?",
        )
        self.assertEqual(
            find_reply("bye"),
            "Goodbye! Have a great day.",
        )
        self.assertGreaterEqual(len(GHANA_RULES), 14)

    def test_validation_9_run_chat_cli_integration(self) -> None:
        stdout = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmpdir,
            patch(
                "builtins.input",
                side_effect=["Akwaaba", "Ete sen?", "Woezɔ", "bye"],
            ),
            patch("sys.stdout", stdout),
        ):
            run_chat(history_dir=tmpdir, profile_path=None)

        output = stdout.getvalue()
        self.assertEqual(output.count("Spelling suggestion"), 0)
        self.assertIn("Bot: Akwaaba! (Welcome!) Glad you are here.", output)
        self.assertIn("Bot: Me ho yɛ! (I am fine!) Thanks for asking.", output)
        self.assertIn("Bot: Woezɔ! (Welcome!) Happy to chat with you.", output)
        self.assertIn("Bot: Goodbye! Have a great day.", output)


if __name__ == "__main__":
    unittest.main()
