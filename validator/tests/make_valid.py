"""Builds validator/tests/valid_cases.xlsx: the full 20-sheet workbook, but only the cases
14-04 and 14-07 (both tier S, so they also have a claims row). Reads ../../cases.xlsx.

Run from the project root:  python validator/tests/make_valid.py
"""
from pathlib import Path
from openpyxl import Workbook, load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KEEP = {"14-04", "14-07"}

source = load_workbook(ROOT / "cases.xlsx", read_only=True)
out = Workbook()
out.remove(out.active)
for ws in source:
    new = out.create_sheet(ws.title)
    for n, row in enumerate(ws.iter_rows(values_only=True)):
        if n == 0 or row[0] in KEEP:                 # header, and the rows of the two kept cases
            new.append(list(row))
out.save(HERE / "valid_cases.xlsx")
print("wrote valid_cases.xlsx with cases", sorted(KEEP))