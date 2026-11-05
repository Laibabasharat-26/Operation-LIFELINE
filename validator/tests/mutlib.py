"""Small helpers shared by make_broken_A.py and make_broken_B.py.

Every broken copy starts from valid_cases.xlsx and changes one thing.
"""
from pathlib import Path
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
VALID = HERE / "valid_cases.xlsx"


def load(path=VALID):
    """A fresh copy of the valid workbook. Not read-only, so it can be edited."""
    return load_workbook(path)


def header(ws):
    return [c.value for c in ws[1]]


def rows(ws, cid):
    """Row numbers (2, 3, ...) of the rows that belong to one case."""
    return [i for i in range(2, ws.max_row + 1) if ws.cell(i, 1).value == cid]


def cell(ws, row, name):
    """The cell in the column whose header is `name`."""
    return ws.cell(row, header(ws).index(name) + 1)


def save(wb, name):
    """Write HERE/<name>.xlsx. The part after the double underscore is the rule that must reject it."""
    wb.save(HERE / f"{name}.xlsx")
    print("wrote", name + ".xlsx")