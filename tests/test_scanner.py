import csv
import unittest

import helpers
import find_ai_charges as fa

AI_NAMES = {"Jasper", "Gamma App", "OpenAI", "Anthropic", "Otter.ai", "Fireflies.ai", "Notion Labs", "Microsoft"}


class Scanner(unittest.TestCase):
    def setUp(self):
        with open(helpers.path("practice", "practice-statement-60-rows.csv"), newline="") as handle:
            self.found = fa.scan(handle)

    def test_finds_all_8_ai_charges(self):
        names = {f[1] for f in self.found}
        self.assertTrue(AI_NAMES <= names, AI_NAMES - names)

    def test_only_one_extra_flag_and_it_is_google(self):
        extra = [f[1] for f in self.found if f[1] not in AI_NAMES]
        self.assertEqual(extra, ["Google Workspace"])

    def test_tricky_names_are_not_called_likely(self):
        levels = {f[1]: f[3] for f in self.found}
        self.assertEqual(levels["Microsoft"], "maybe")
        self.assertEqual(levels["Notion Labs"], "maybe")

    def test_bad_header(self):
        import io
        with self.assertRaises(ValueError):
            fa.scan(io.StringIO("name,price\nA,1\n"))


class PracticeFile(unittest.TestCase):
    def setUp(self):
        with open(helpers.path("practice", "practice-statement-60-rows.csv"), newline="") as handle:
            self.rows = list(csv.DictReader(handle))

    def test_exactly_60_rows(self):
        self.assertEqual(len(self.rows), 60)

    def test_amounts_are_numbers(self):
        for r in self.rows:
            float(r["amount"])

    def test_answer_key_matches_file(self):
        with open(helpers.path("practice", "answer-key.md")) as handle:
            key = handle.read()
        listed = []
        for line in key.splitlines():
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) == 6 and parts[0].isdigit():
                listed.append((int(parts[0]), parts[2], parts[3]))
        self.assertEqual(len(listed), 8)
        for number, company, amount in listed:
            row = self.rows[number - 1]
            self.assertEqual((row["company"], row["amount"]), (company, amount))
        self.assertIn("754.99", key)
        self.assertIn("160.99", key)
        self.assertAlmostEqual(sum(float(self.rows[n - 1]["amount"]) for n, _, _ in listed), 754.99, places=2)


if __name__ == "__main__":
    unittest.main()
