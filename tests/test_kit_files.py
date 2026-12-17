import os
import re
import unittest

import helpers

DASHES = "".join(chr(code) for code in (0x2014, 0x2013, 0x2012, 0x2015, 0x2212))


class Prompts(unittest.TestCase):
    def setUp(self):
        folder = helpers.path("prompts")
        self.files = sorted(f for f in os.listdir(folder) if f.endswith(".md"))

    def read(self, name):
        with open(helpers.path("prompts", name), encoding="utf-8") as handle:
            return handle.read()

    def test_exactly_5_prompts(self):
        self.assertEqual(len(self.files), 5)

    def test_every_prompt_has_privacy_and_never_guess(self):
        privacy = ("Only give it the company name and the amount for each charge, "
                   "remove card numbers, names and everything else")
        for name in self.files:
            text = self.read(name)
            self.assertIn(privacy, text, name)
            self.assertIn("Never guess a number", text, name)
            self.assertIn("I don't know", text, name)
            self.assertIn("ask me", text.lower(), name)
            self.assertIn("What this does:", text, name)
            self.assertIn("What to paste:", text, name)


class Text(unittest.TestCase):
    def test_no_dash_characters_anywhere(self):
        for path in helpers.text_files():
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            for ch in DASHES:
                self.assertNotIn(ch, text, path)

    def test_no_private_strings(self):
        at = chr(64)
        bad = ["/Us" + "ers/", "drive" + r"\.google", "docs" + r"\.google", "notion" + r"\.so",
               r"[\w.]+" + at + r"[\w.]+\.\w+"]
        for path in helpers.text_files():
            if path.endswith("LICENSE"):
                continue
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            for pattern in bad:
                self.assertIsNone(re.search(pattern, text), (path, pattern))

    def test_example_wording_in_docs(self):
        with open(helpers.path("docs", "01-how-the-ledger-works.md"), encoding="utf-8") as handle:
            text = handle.read()
        for word in ("$230", "$400", "$100", "$70"):
            self.assertIn(word, text)

    def test_required_files_exist(self):
        for name in ("README.md", "LICENSE", "CHANGELOG.md", "QUICK-START-PROMPT.md", ".gitignore",
                     "ledger/ai-payback-ledger.xlsx", "ledger/ai-payback-ledger.csv",
                     "docs/01-how-the-ledger-works.md", "docs/02-the-3-wrong-directions.md",
                     "docs/03-privacy-and-what-to-paste.md", "docs/04-honest-limits.md"):
            self.assertTrue(os.path.exists(helpers.path(*name.split("/"))), name)


if __name__ == "__main__":
    unittest.main()
