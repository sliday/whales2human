"""Offline test for tools/who_was_asked.py: python3 -I tools/test_who_was_asked.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import who_was_asked as w


def post(body):
    return {"body": body, "created_at": "2026-12-22T18:36:59Z", "user": {"login": "someone"}, "html_url": "link"}


class WhoWasAskedTests(unittest.TestCase):
    def test_finds_the_line_whatever_the_case_or_accent(self):
        said = [post("Thanks!\n| 2017\u201320 Azores tags | please avoid duplicate outreach |"), post("Asked the Kaik\u014dura team")]
        self.assertEqual([lines for _, lines in w.mentions(["azores"], said)], [["| 2017\u201320 Azores tags | please avoid duplicate outreach |"]])
        self.assertEqual(len(list(w.mentions(["Kaikoura"], said))), 1)

    def test_letters_without_an_accent_to_take_off(self):
        said = [post("Østvold, Næss, Łukasz and Weiß")]
        for word in ("Ostvold", "Østvold", "Naess", "lukasz", "Weiss", "WEIẞ"):
            self.assertEqual(len(list(w.mentions([word], said))), 1, word)

    def test_whole_words_only_and_empty_posts(self):
        self.assertEqual(list(w.mentions(["Silva"], [post("Silvana wrote"), post(None)])), [])


if __name__ == "__main__":
    unittest.main()
