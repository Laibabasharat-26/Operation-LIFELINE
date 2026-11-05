# Validator tests

Run everything from the project root.

| File | Defect | Rejected by |
|---|---|---|
| `valid_cases.xlsx` | none: cases 14-04 (study 5) and 14-07 (study 2) | passes (run with `--allow-partial`) |
| `broken_A_disconnected__V4.xlsx` | every road of one location deleted, the network falls apart | V4 |
| `broken_A_wave_overlap__V4.xlsx` | the same road is closed in two waves | V4 |
| `broken_A_dup_serial__V3.xlsx` | two crates have the same serial | V3 |
| `broken_A_tour_not_perm__V6b.xlsx` | the tour repeats a site | V6b |
| `broken_A_weight_range__V2.xlsx` | a crate weighs 21 kg (limit 20) | V2 |
| `broken_A_degree__V7b.xlsx` | one location gets 5 roads (study 5 allows 4) | V7b |
| `broken_A_drum_proportional__V2b.xlsx` | every drum price is proportional to length | V2b |
| `broken_B_pattern_count__V5a.xlsx` | one pattern count is off by one | V5a |
| `broken_B_edit_bound__V5a.xlsx` | edit_bound is below the true edit distance | V5a |
| `broken_B_claim__V5b.xlsx` | the claimed best cargo value is off by one | V5b |
| `broken_B_cover__V6a.xlsx` | a node is removed from the planted cover | V6a |
| `broken_B_unsat_rule__V6a.xlsx` | one planted switch is flipped so a safety rule fails | V6a |
| `broken_B_ration_sum__V6a.xlsx` | one planted ration value is changed | V6a |
| `broken_B_header__V1.xlsx` | a column header is renamed | V1 |

## Commands

Run these commands from the project root:

```bash
python validator/tests/make_valid.py
```
Rebuilds `valid_cases.xlsx` from `cases.xlsx`.

```bash
python validator/tests/make_broken_A.py
```
Rebuilds the broken copies of 14-04.

```bash
python validator/tests/make_broken_B.py
```
Rebuilds the broken copies of 14-07.

```bash
python validator/tests/run_tests.py
```
Runs all tests and writes `validation_report.txt` in the project root.

## Expected result

The test runner should display 14 lines starting with `REJECTED:`, one for each broken Excel file.

The final output should be:

```text
Wrote validation_report.txt. Expectations failed: 0.
```

The command exits with code 0 when all expectations are met.