# LIFELINE: Algorithmic Relief-Command Engine (Iteration 1)

Design and Analysis of Algorithms, FAST-NUCES Islamabad. Group 14.
Laiba Basharat (24I-2041, B), Anamta Tariq (24I-0103, B), Imtishal Haq (24I-2556, B).

## What is here

| Item | What it is |
|---|---|
| `cases.xlsx` | the 50 generated cases (written by the generator, never edited by hand) |
| `generator/` | writes `cases.xlsx` from the group seed (14); see `generator/README.md` |
| `validator/` | checks `cases.xlsx` against Section 4 (V1 to V8 and the variety rules); `validator/tests/` holds the valid and broken test files |
| `validation_report.txt` | output of the validator: PASS for all 50 cases and the rejection of every broken copy |
| `approach.md`, `approach.pdf` | the two-page approach note |
| `proposal.pdf` | the two-page algorithm-selection report and work division |
| `docs/` | the parts the approach note and proposal were assembled from, and `case_stats.py` |
| `repository.txt`, `members.txt` | repository link, names, roll numbers, sections and group number |

## Reproduce everything (from this folder)

    python -m pip install -r requirements.txt
    python generator/generate.py
    python validator/validate.py cases.xlsx
    python validator/tests/run_tests.py

The only library used is `openpyxl`, to read and write the workbook. All algorithms (generation, validation, the exhaustive searches for the tier S claims) are our own code.