"""Seven broken copies of case 14-07 (tier S, study 2 Mountain Earthquake).
Each file changes one thing in valid_cases.xlsx. The text after the double underscore in the
file name is the rule label that must reject the file.

  broken_B_pattern_count__V5a   one pattern count is off by one
  broken_B_edit_bound__V5a      edit_bound is below the true edit distance
  broken_B_claim__V5b           the claimed best cargo value is off by one
  broken_B_cover__V6a           a node is removed from the planted cover
  broken_B_unsat_rule__V6a      one planted switch is flipped so a rule fails
  broken_B_ration_sum__V6a      one planted ration value is changed
  broken_B_header__V1           a column header is renamed

Run from the project root:  python validator/tests/make_broken_B.py
"""
from mutlib import load, rows, cell, save

CID = "14-07"


def pattern_count():
    wb = load()
    pats = wb["radio_patterns"]
    r = rows(pats, CID)[0]
    cell(pats, r, "count").value += 1
    save(wb, "broken_B_pattern_count__V5a")


def edit_bound():
    wb = load()
    cases = wb["cases"]
    cell(cases, rows(cases, CID)[0], "edit_bound").value = 0     # the two reports differ, so 0 is too low
    save(wb, "broken_B_edit_bound__V5a")


def claim():
    wb = load()
    claims = wb["claims"]
    cell(claims, rows(claims, CID)[0], "cargo_opt").value += 1
    save(wb, "broken_B_claim__V5b")


def cover():
    wb = load()
    cov = wb["sensor_cover"]
    cov.delete_rows(rows(cov, CID)[0])
    save(wb, "broken_B_cover__V6a")


def unsat_rule():
    wb = load()
    rules, planted = wb["safety_rules"], wb["safety_planted"]
    value = {cell(planted, r, "switch").value: r for r in rows(planted, CID)}   # switch -> row
    for r in rows(rules, CID):
        lits = [cell(rules, r, name).value for name in ("lit_1", "lit_2", "lit_3")]
        true_lits = [x for x in lits if cell(planted, value[abs(x)], "value").value == (1 if x > 0 else 0)]
        if len(true_lits) == 1:                                  # flipping this switch breaks the rule
            c = cell(planted, value[abs(true_lits[0])], "value")
            c.value = 1 - c.value
            break
    else:
        raise SystemExit("no rule with exactly one true literal in this case")
    save(wb, "broken_B_unsat_rule__V6a")


def ration_sum():
    wb = load()
    rat = wb["rations"]
    r = [r for r in rows(rat, CID) if cell(rat, r, "planted").value == 1][0]
    c = cell(rat, r, "value")
    c.value = c.value + 1 if c.value < 1000 else c.value - 1
    save(wb, "broken_B_ration_sum__V6a")


def header():
    wb = load()
    ws = wb["crates"]
    ws.cell(1, 4).value = "weight_kg"                            # column 4 is "weight"
    save(wb, "broken_B_header__V1")


if __name__ == "__main__":
    pattern_count()
    edit_bound()
    claim()
    cover()
    unsat_rule()
    ration_sum()
    header()
