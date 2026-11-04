"""Variety rule 4: no two cases are equal in any module of size 8 or more.

A module is the set of rows one sheet holds for one case (case_id left out).
"""


def check_no_equal_modules(rows, min_size=8):
    problems = []
    for sheet, sheet_rows in rows.items():
        if sheet == "cases":
            continue
        by_case = {}
        for r in sheet_rows:
            by_case.setdefault(r[0], []).append(tuple(r[1:]))
        seen = {}
        for cid, module in by_case.items():
            if len(module) < min_size:
                continue
            key = tuple(module)
            if key in seen:
                problems.append(f"{sheet}: {seen[key]} and {cid} are equal")
            else:
                seen[key] = cid
    return problems