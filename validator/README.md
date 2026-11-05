# \# Validator

# 

# Reads `cases.xlsx` only, recomputes everything and prints PASS or the broken rules for every case.

# It does not import the generator and does not trust any field the generator wrote.

# 

# Run from the project root:

# 

# &#x20;   python validator/validate.py cases.xlsx

# 

# Strict mode: all 50 cases, every check (V1 to V8) and the cross-case variety rules.

# 

# &#x20;   python validator/validate.py FILE.xlsx --allow-partial

# 

# For the small test files in `validator/tests/`: any number of cases, the variety rules are skipped.

# Everything else is still checked.

# 

# Rebuild the report (runs the strict check, the valid test file and every broken copy):

# 

# &#x20;   python validator/tests/run\_tests.py

# 

# This writes `validation\_report.txt`.

