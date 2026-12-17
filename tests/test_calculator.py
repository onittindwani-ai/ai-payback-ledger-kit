import io
import unittest
from contextlib import redirect_stdout
from decimal import Decimal

import helpers  # noqa: F401  (sets the import path)
import ledger_calc as lc

HEADER = ("tool,monthly_price,hours_fixing_per_month,hourly_cost,hours_saved_per_month,"
          "saved_time_used,other_money_earned,mistakes_cost,fix_done\n")


class WorkedExample(unittest.TestCase):
    def test_example_numbers(self):
        r = lc.example_row()
        self.assertEqual(r.true_cost, 230)
        self.assertEqual(r.earned, 400)
        self.assertEqual(r.mistakes, 100)
        self.assertEqual(r.net, 70)
        self.assertEqual(r.verdict, lc.KEEP)

    def test_example_command_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = lc.main(["--example"])
        out = buf.getvalue()
        self.assertEqual(code, 0)
        for line in ("Column 1  True cost          $230", "Column 2  Earned or saved    $400",
                     "Column 3  Mistakes cost      $100", "Column 4  Net                $70 a month"):
            self.assertIn(line, out)

    def test_csv_file_in_kit_gives_70(self):
        with open(helpers.path("ledger", "ai-payback-ledger.csv"), newline="") as handle:
            rows = lc.read_rows(handle)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].net, 70)


class Verdicts(unittest.TestCase):
    def test_negative_net_is_fix_for_30_days(self):
        r = lc.compute("T", Decimal(100), Decimal(10), Decimal(40), Decimal(2), Decimal(0), Decimal(50))
        self.assertLess(r.net, 0)
        self.assertEqual(r.verdict, lc.FIX)

    def test_negative_after_fix_is_cancel(self):
        r = lc.compute("T", Decimal(100), Decimal(10), Decimal(40), Decimal(2), Decimal(0), Decimal(50),
                       fix_done=True)
        self.assertEqual(r.verdict, lc.CANCEL)

    def test_positive_stays_keep_even_after_fix(self):
        r = lc.compute("T", Decimal(30), Decimal(5), Decimal(40), Decimal(10), Decimal(0), Decimal(100),
                       fix_done=True)
        self.assertEqual(r.verdict, lc.KEEP)

    def test_zero_net_is_not_keep(self):
        r = lc.compute("T", Decimal(0), Decimal(0), Decimal(40), Decimal(0), Decimal(0), Decimal(0))
        self.assertEqual(r.net, 0)
        self.assertEqual(r.verdict, lc.FIX)

    def test_saved_time_that_went_nowhere_counts_zero(self):
        r = lc.compute("T", Decimal(30), Decimal(5), Decimal(40), Decimal(10), Decimal(0), Decimal(0),
                       saved_time_used=False)
        self.assertEqual(r.earned, 0)
        self.assertEqual(r.net, -230)


class BadInput(unittest.TestCase):
    def test_empty_file(self):
        with self.assertRaises(lc.LedgerError) as ctx:
            lc.read_rows(io.StringIO(""))
        self.assertIn("empty", str(ctx.exception))

    def test_header_only(self):
        with self.assertRaises(lc.LedgerError) as ctx:
            lc.read_rows(io.StringIO(HEADER))
        self.assertIn("no AI tools", str(ctx.exception))

    def test_blank_number(self):
        with self.assertRaises(lc.LedgerError) as ctx:
            lc.read_rows(io.StringIO(HEADER + "Tool,30,,40,10,yes,0,0,no\n"))
        self.assertIn("hours_fixing_per_month", str(ctx.exception))

    def test_not_a_number(self):
        with self.assertRaises(lc.LedgerError):
            lc.read_rows(io.StringIO(HEADER + "Tool,thirty,5,40,10,yes,0,0,no\n"))

    def test_negative_number(self):
        with self.assertRaises(lc.LedgerError):
            lc.read_rows(io.StringIO(HEADER + "Tool,30,5,40,-10,yes,0,0,no\n"))

    def test_missing_column(self):
        with self.assertRaises(lc.LedgerError) as ctx:
            lc.read_rows(io.StringIO("tool,monthly_price\nA,3\n"))
        self.assertIn("missing", str(ctx.exception))

    def test_cli_returns_2_on_bad_file(self):
        self.assertEqual(lc.main(["/no/such/file.csv"]), 2)


if __name__ == "__main__":
    unittest.main()
