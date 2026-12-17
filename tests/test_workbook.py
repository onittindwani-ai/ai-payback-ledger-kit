import re
import unittest

import helpers
import ledger_calc as lc

try:
    import openpyxl
except ImportError:  # the workbook tests need openpyxl, nothing else does
    openpyxl = None

CELL = re.compile(r"\$?([A-Z]+)\$?(\d+)")


def evaluate(ws, formula):
    """Tiny evaluator for the formulas this workbook uses (IF, LOWER, + - * and comparisons)."""
    expr = formula.lstrip("=")

    def ref(match):
        value = ws[f"{match.group(1)}{match.group(2)}"].value
        if isinstance(value, str) and value.startswith("="):
            value = evaluate(ws, value)
        return repr("" if value is None else value)

    expr = CELL.sub(ref, expr)
    expr = re.sub(r"(?<![<>=!])=(?!=)", "==", expr)
    env = {"IF": lambda c, a, b: a if c else b, "LOWER": lambda s: str(s).lower()}
    return eval(expr, {"__builtins__": {}}, env)


@unittest.skipIf(openpyxl is None, "openpyxl not installed")
class Workbook(unittest.TestCase):
    def setUp(self):
        self.wb = openpyxl.load_workbook(helpers.path("ledger", "ai-payback-ledger.xlsx"))

    def test_sheets(self):
        self.assertEqual(self.wb.sheetnames, ["AI list", "Ledger", "Example"])

    def test_formulas_reference_the_right_cells(self):
        for name in ("Ledger", "Example"):
            ws = self.wb[name]
            rows = range(4, 24) if name == "Ledger" else [4]
            for r in rows:
                self.assertEqual(ws[f"H{r}"].value, f'=IF($A{r}="","",B{r}+C{r}*$B$1)')
                self.assertIn(f"D{r}*$B$1", ws[f"I{r}"].value)
                self.assertIn(f"F{r}", ws[f"I{r}"].value)
                self.assertEqual(ws[f"K{r}"].value, f'=IF($A{r}="","",I{r}-H{r}-J{r})')
                v = ws[f"L{r}"].value
                for text in ("KEEP AND DOUBLE DOWN", "FIX FOR 30 DAYS", "CANCEL AFTER 30 DAYS FIX", f"K{r}>0", f"G{r}"):
                    self.assertIn(text, v)

    def test_example_sheet_evaluates_to_70(self):
        ws = self.wb["Example"]
        self.assertEqual(evaluate(ws, ws["H4"].value), 230)
        self.assertEqual(evaluate(ws, ws["I4"].value), 400)
        self.assertEqual(ws["J4"].value, 100)
        self.assertEqual(evaluate(ws, ws["K4"].value), 70)
        self.assertEqual(evaluate(ws, ws["L4"].value), "KEEP AND DOUBLE DOWN")

    def test_ledger_formulas_match_the_calculator(self):
        ws = self.wb["Ledger"]
        cases = [  # price, fix, saved, used, other, fixdone, mistakes
            (30, 5, 10, "yes", 0, "no", 100),
            (100, 10, 2, "yes", 0, "no", 50),
            (100, 10, 2, "yes", 0, "yes", 50),
            (30, 5, 10, "no", 0, "no", 0),
            (50, 1, 3, "yes", 200, "no", 20),
        ]
        for price, fix, saved, used, other, done, mistakes in cases:
            ws["B1"] = 40
            for col, val in zip("ABCDEFGJ", ["T", price, fix, saved, used, other, done, mistakes]):
                ws[f"{col}4"] = val
            row = lc.compute("T", *(lc.Decimal(x) for x in (price, fix, 40, saved, other, mistakes)),
                             saved_time_used=(used == "yes"), fix_done=(done == "yes"))
            self.assertEqual(evaluate(ws, ws["H4"].value), row.true_cost)
            self.assertEqual(evaluate(ws, ws["I4"].value), row.earned)
            self.assertEqual(evaluate(ws, ws["K4"].value), row.net)
            self.assertEqual(evaluate(ws, ws["L4"].value), row.verdict)

    def test_hourly_cost_cell_and_totals(self):
        ws = self.wb["Ledger"]
        self.assertEqual(ws["B1"].value, 40)
        self.assertEqual(ws["K24"].value, "=SUM(K4:K23)")


if __name__ == "__main__":
    unittest.main()
