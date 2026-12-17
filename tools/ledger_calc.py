#!/usr/bin/env python3
"""AI Payback Ledger calculator.

Reads a CSV of ledger inputs and prints the 4 columns and the verdict for each
AI tool, plus totals. Standard library only. No network, no accounts.

Usage:
    python3 tools/ledger_calc.py --example
    python3 tools/ledger_calc.py ledger/ai-payback-ledger.csv

Input columns (header names, any order):
    tool, monthly_price, hours_fixing_per_month, hourly_cost,
    hours_saved_per_month, other_money_earned, mistakes_cost
Optional columns:
    saved_time_used   "yes" or "no". Saved time counts only if it went into
                      other work. If the column is missing, every row counts as yes.
    fix_done          "yes" if the 30 day fix has already been tried. Default "no".
Any other column is ignored.
"""
import argparse
import csv
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

REQUIRED = [
    "tool",
    "monthly_price",
    "hours_fixing_per_month",
    "hourly_cost",
    "hours_saved_per_month",
    "other_money_earned",
    "mistakes_cost",
]

KEEP = "KEEP AND DOUBLE DOWN"
FIX = "FIX FOR 30 DAYS"
CANCEL = "CANCEL AFTER 30 DAYS FIX"


class LedgerError(ValueError):
    """Raised when the input cannot be used. The message says what to fix."""


@dataclass(frozen=True)
class Row:
    tool: str
    true_cost: Decimal
    earned: Decimal
    mistakes: Decimal
    net: Decimal
    verdict: str


def verdict_for(net, fix_done=False):
    """Net above zero keeps the tool. Anything else is a fix, then a cancel."""
    if net > 0:
        return KEEP
    return CANCEL if fix_done else FIX


def compute(tool, price, fix_hours, hourly, saved_hours, other_money, mistakes,
            saved_time_used=True, fix_done=False):
    """Return a Row. All money in the same currency, hours as numbers."""
    for name, value in (("monthly_price", price), ("hours_fixing_per_month", fix_hours),
                        ("hourly_cost", hourly), ("hours_saved_per_month", saved_hours),
                        ("other_money_earned", other_money), ("mistakes_cost", mistakes)):
        if value < 0:
            raise LedgerError(f"{name} for '{tool}' is below zero. Use 0 or more.")
    true_cost = price + fix_hours * hourly
    earned = (saved_hours * hourly if saved_time_used else Decimal(0)) + other_money
    net = earned - true_cost - mistakes
    return Row(tool, true_cost, earned, mistakes, net, verdict_for(net, fix_done))


def _number(text, column, tool, line):
    text = (text or "").strip().replace("$", "").replace(",", "")
    if text == "":
        raise LedgerError(
            f"Line {line}: '{column}' is empty for '{tool}'. Type a number, or 0 if there is none."
        )
    try:
        return Decimal(text)
    except InvalidOperation:
        raise LedgerError(f"Line {line}: '{column}' for '{tool}' is '{text}', which is not a number.")


def _yes(text, default):
    text = (text or "").strip().lower()
    if text == "":
        return default
    if text in ("yes", "y"):
        return True
    if text in ("no", "n"):
        return False
    raise LedgerError(f"Expected yes or no, got '{text}'.")


def read_rows(lines):
    """Parse CSV lines into Row objects. Raises LedgerError with a clear message."""
    reader = csv.DictReader(lines)
    if reader.fieldnames is None:
        raise LedgerError("The file is empty. It needs a header line and at least one AI tool.")
    header = [h.strip().lower() for h in reader.fieldnames if h]
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        raise LedgerError("The header is missing these columns: " + ", ".join(missing))
    rows = []
    for line, raw in enumerate(reader, start=2):
        rec = {(k or "").strip().lower(): v for k, v in raw.items()}
        if not any((v or "").strip() for v in rec.values()):
            continue
        tool = (rec.get("tool") or "").strip()
        if not tool:
            raise LedgerError(f"Line {line}: the tool name is empty.")
        try:
            used = _yes(rec.get("saved_time_used"), True)
            done = _yes(rec.get("fix_done"), False)
        except LedgerError as exc:
            raise LedgerError(f"Line {line}: {exc}")
        nums = [_number(rec.get(c), c, tool, line) for c in REQUIRED[1:]]
        rows.append(compute(tool, *nums, saved_time_used=used, fix_done=done))
    if not rows:
        raise LedgerError("The file has a header but no AI tools. Add one row per AI tool.")
    return rows


def money(value):
    value = Decimal(value)
    if value == value.to_integral_value():
        return f"${int(value)}"
    return f"${value.quantize(Decimal('0.01'))}"


def format_rows(rows):
    out = []
    for r in rows:
        out.append(f"{r.tool}")
        out.append(f"  Column 1  True cost          {money(r.true_cost)}")
        out.append(f"  Column 2  Earned or saved    {money(r.earned)}")
        out.append(f"  Column 3  Mistakes cost      {money(r.mistakes)}")
        out.append(f"  Column 4  Net                {money(r.net)} a month")
        out.append(f"  Verdict   {r.verdict}")
        out.append("")
    total = lambda f: sum((getattr(r, f) for r in rows), Decimal(0))
    out.append("Totals for all tools")
    out.append(f"  Column 1  True cost          {money(total('true_cost'))}")
    out.append(f"  Column 2  Earned or saved    {money(total('earned'))}")
    out.append(f"  Column 3  Mistakes cost      {money(total('mistakes'))}")
    out.append(f"  Column 4  Net                {money(total('net'))} a month")
    return "\n".join(out)


def example_row():
    """The worked example from the video: $30 tool, 5 hours fixing at $40,
    10 hours saved, one $100 refund."""
    return compute("Example AI tool", Decimal(30), Decimal(5), Decimal(40),
                   Decimal(10), Decimal(0), Decimal(100))


def format_example():
    r = example_row()
    lines = [
        "Worked example: one AI tool",
        "  The tool costs $30 a month.",
        "  Someone spends 5 hours a month fixing it. 5 x $40 = $200 of time.",
        f"  Column 1  True cost          {money(r.true_cost)}   ($30 + $200)",
        "  It took 10 hours off the team. 10 x $40 = $400.",
        f"  Column 2  Earned or saved    {money(r.earned)}",
        f"  Column 3  Mistakes cost      {money(r.mistakes)}   (1 refund)",
        f"  Column 4  Net                {money(r.net)} a month   ($400 minus $230 minus $100)",
        f"  Verdict   {r.verdict}",
    ]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="AI Payback Ledger calculator")
    parser.add_argument("csv_file", nargs="?", help="CSV of ledger inputs")
    parser.add_argument("--example", action="store_true", help="print the worked example")
    args = parser.parse_args(argv)
    if args.example:
        print(format_example())
        return 0
    if not args.csv_file:
        parser.error("give a CSV file, or use --example")
    try:
        with open(args.csv_file, newline="", encoding="utf-8") as handle:
            rows = read_rows(handle)
    except OSError as exc:
        print(f"Could not open the file: {exc}", file=sys.stderr)
        return 2
    except LedgerError as exc:
        print(f"Cannot use this file. {exc}", file=sys.stderr)
        return 2
    print(format_rows(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
