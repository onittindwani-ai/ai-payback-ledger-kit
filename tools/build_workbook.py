#!/usr/bin/env python3
"""Builds ledger/ai-payback-ledger.xlsx. You do not need to run this.

The finished workbook is already in the ledger folder. This script is here so you
can see how it was made, or rebuild it. It needs openpyxl (pip install openpyxl),
which is the only thing in the kit that is not part of Python itself.

Usage:
    python3 tools/build_workbook.py
"""
import os
import sys

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    sys.exit("openpyxl is not installed. The finished workbook is already in the ledger folder.")

FIRST, LAST = 4, 23  # ledger data rows
INPUT = PatternFill("solid", fgColor="FFF4C2")
CALC = PatternFill("solid", fgColor="E3F0FF")
HEAD = Font(bold=True)

LEDGER_HEAD = [
    "AI tool", "Monthly price", "Hours a month spent checking and fixing it",
    "Hours a month it took off the team", "Did that saved time go into other work? (yes or no)",
    "Other money you can point to (a sale it helped close)", "Has the 30 day fix been tried? (yes or no)",
    "Column 1: True cost", "Column 2: Earned or saved", "Column 3: Mistakes cost",
    "Column 4: Net", "Verdict",
]


def formulas(r):
    """The four formulas and the verdict for row r. Hourly cost lives in B1."""
    return {
        "H": f'=IF($A{r}="","",B{r}+C{r}*$B$1)',
        "I": f'=IF($A{r}="","",IF(LOWER(E{r})="yes",D{r}*$B$1,0)+F{r})',
        "K": f'=IF($A{r}="","",I{r}-H{r}-J{r})',
        "L": (f'=IF($A{r}="","",IF(K{r}>0,"KEEP AND DOUBLE DOWN",'
              f'IF(LOWER(G{r})="yes","CANCEL AFTER 30 DAYS FIX","FIX FOR 30 DAYS")))'),
    }


def style_sheet(ws, widths):
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def head_row(ws, row, titles):
    for i, title in enumerate(titles, start=1):
        cell = ws.cell(row=row, column=i, value=title)
        cell.font = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[row].height = 62


def fill_ledger_row(ws, r, values=None):
    values = values or {}
    for col in "ABCDEFGJ":
        ws[f"{col}{r}"].fill = INPUT
        if col in values:
            ws[f"{col}{r}"] = values[col]
    for col, formula in formulas(r).items():
        ws[f"{col}{r}"] = formula
        ws[f"{col}{r}"].fill = CALC
    for col in "BHIJK":
        ws[f"{col}{r}"].number_format = '$#,##0.00'


def build(path):
    wb = Workbook()

    ws = wb.active
    ws.title = "AI list"
    ws["A1"] = "Step 1: every AI you pay for. One person responsible and one job in one sentence for each."
    ws["A1"].font = HEAD
    ws["A2"] = "If nobody is responsible for a tool, pause it until someone is."
    head_row(ws, 3, ["AI tool", "Who is responsible (one person)", "Its 1 job in 1 sentence",
                     "Monthly price", "Status"])
    for r in range(4, 24):
        for col in "ABCDE":
            ws[f"{col}{r}"].fill = INPUT
        ws[f"D{r}"].number_format = '$#,##0.00'
    status = DataValidation(type="list", formula1='"Active,Paused until someone is responsible,Cancelled"',
                            allow_blank=True)
    ws.add_data_validation(status)
    status.add("E4:E23")
    style_sheet(ws, {"A": 26, "B": 30, "C": 54, "D": 14, "E": 38})

    ws = wb.create_sheet("Ledger")
    ws["A1"] = "Hourly cost of time (US dollars)"
    ws["A1"].font = HEAD
    ws["B1"] = 40
    ws["B1"].fill = INPUT
    ws["B1"].number_format = '$#,##0.00'
    ws["C1"] = "Change this to what an hour of your team's time really costs you."
    ws["A2"] = "Yellow cells are for you. Blue cells work themselves out. One row per AI tool, per month."
    head_row(ws, 3, LEDGER_HEAD)
    yes_no = DataValidation(type="list", formula1='"yes,no"', allow_blank=True)
    ws.add_data_validation(yes_no)
    yes_no.add(f"E{FIRST}:E{LAST}")
    yes_no.add(f"G{FIRST}:G{LAST}")
    for r in range(FIRST, LAST + 1):
        fill_ledger_row(ws, r)
    total = LAST + 1
    ws[f"A{total}"] = "Totals"
    ws[f"A{total}"].font = HEAD
    for col in "HIJK":
        ws[f"{col}{total}"] = f"=SUM({col}{FIRST}:{col}{LAST})"
        ws[f"{col}{total}"].number_format = '$#,##0.00'
        ws[f"{col}{total}"].font = HEAD
    ws["J3"].value = "Column 3: Mistakes cost (type it in, a rough number is fine)"
    style_sheet(ws, {"A": 26, "B": 14, "C": 18, "D": 18, "E": 22, "F": 22, "G": 20,
                     "H": 16, "I": 16, "J": 18, "K": 14, "L": 30})
    ws.freeze_panes = "B4"

    ws = wb.create_sheet("Example")
    ws["A1"] = "Hourly cost of time (US dollars)"
    ws["A1"].font = HEAD
    ws["B1"] = 40
    ws["A2"] = "The worked example. A made up tool, so you can see the four columns work."
    head_row(ws, 3, LEDGER_HEAD)
    fill_ledger_row(ws, 4, {"A": "Example AI writing helper", "B": 30, "C": 5, "D": 10,
                            "E": "yes", "F": 0, "G": "no", "J": 100})
    ws["A6"] = "How to read it"
    ws["A6"].font = HEAD
    notes = [
        "Column 1 true cost: $30 for the tool plus 5 hours of fixing at $40 an hour ($200) = $230.",
        "Column 2 earned or saved: it took 10 hours off the team, 10 hours at $40 = $400.",
        "Column 3 mistakes cost: 1 refund of $100.",
        "Column 4 net: $400 minus $230 minus $100 = $70 a month.",
        "Net is above zero, so the verdict is KEEP AND DOUBLE DOWN: give it more work.",
    ]
    for i, text in enumerate(notes, start=7):
        ws[f"A{i}"] = text
    style_sheet(ws, {"A": 30, "B": 14, "C": 18, "D": 18, "E": 22, "F": 22, "G": 20,
                     "H": 16, "I": 16, "J": 18, "K": 14, "L": 30})

    wb.save(path)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ledger", "ai-payback-ledger.xlsx")
    build(os.path.normpath(out))
    print("Wrote", os.path.normpath(out))
