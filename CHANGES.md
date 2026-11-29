# Changes and decisions after the proposal

Master dataset version used: Kaggle memoshine/lifeline-master-dataset, downloaded November 2026 (checksums in data/master/CHECKSUMS.txt, see VERSION.txt)

Every change to a problem definition or algorithm choice after the proposal goes here, with the reason.

## Decisions where the project statement is open

| # | Question | What we chose | Reason |
|---|---|---|---|
| 1 | Module C baseline | Brute force for tier S (check) and greedy-by-value as the rule of thumb for large inputs | brute force cannot run on large n; greedy-by-value is the natural fast rule for the value objective |
| 2 | Day 2 "every minutes value is multiplied by 1.5 and rounded up" | Road minutes: ceil(1.5 * m) | the only "minutes" in the network |
| 3 | Do day changes stack? | No. Each day starts from the base case; only the blocked-road sets of days 6 and 7 are "all waves" | the table lists changes per day |
| 4 | Wave numbers | The case's waves are numbered from 1; "wave i" means the i-th distinct wave number (i mod number of waves) | statement counts waves from 0 |
| 5 | Which modules the campaign uses | A, B, C, D | statement needs at least three connected modules |
| 6 | Module F closures | No closures when F runs alone (`run_on_case(case, blocked=None)`); the campaign passes the closed roads of the day if F is added to it | statement gives no closure for F alone |
| 7 | Module I: "two long numbers built from the serials" | X = serials of the first half of the crates (crate_id order), Y = the second half, 8 digits per serial | statement says only "built from the serials"; Phase 1 used 8 digits per crate |
| 8 | Pattern positions in module E | 0-based start positions | any fixed convention works if stated |
| 9 | Held-Karp limit | exact for 15 sites or fewer, nearest neighbour + 2-opt (marked as heuristic) above | O(n^2 2^n) memory and time |
| 10 | Vertex cover on big cases | exact branching with a node budget of 200000; if it runs out the result says BUDGET_EXCEEDED and gives a greedy cover and a matching lower bound. The real cases are planted and never reach the budget | exact cover is exponential in k |
| 11 | Capacity for pooled crates in experiments (module A) | capacity = 0.35 x total weight of the pooled crates, at most 7462 | the capacity must grow with n or the problem becomes trivial |
| 12 | Greedy knapsack baseline | take a crate if it still fits, otherwise skip it and continue | the usual greedy; trap 47 still defeats it |
| 13 | Big integers | limbs of base 10000 in Karatsuba and schoolbook; Python int used only to check | no int * int inside the algorithm |

## Changes to the proposal and to the first version of the code

| # | Change | Reason |
|---|---|---|
| 14 | Baseline of the drum cutting in G is greedy by price per length. Plain recursion O(2^L) is only a check for tier S | recursion cannot run on large L, so it cannot be a baseline in the experiments |
| 15 | `pool_cases(cases)` pools all the cases it is given; the caller slices the list | the count argument was never needed |
| 16 | Own `ordered(items, key)` (merge sort) replaces `sorted()` and `.sort()` everywhere in `src/` | rule 4; enforced by `tests/unit/test_rules.py`. Only the output check of D uses `heapq`, labelled as a check |
| 17 | The campaign calls `check_case`. Fatal problems (duplicate ids, malformed rows) give `INVALID_INPUT` for every day; range problems are warnings and the run goes on | the validation layer was not used before |
| 18 | The modules skip malformed rows and bad capacities and return `INVALID`, `NO_HQ` or an empty result instead of raising | rule 7 |
| 19 | The loader reads CSV with `utf-8-sig` | Excel adds a BOM; the old loader failed with `KeyError: 'case_id'` |
| 20 | G and H use no recursion for the bracketing string, the bracketing check and the pure-literal rule | a chain of more than about 1000 matrices or switches overflowed the stack |
| 21 | The campaign reports the largest window count and the largest window value as two schedules, with the count and value of each | one "count/value" pair mixed two different schedules |
| 22 | The CLI has `--days N` and `--brief` and prints decisions and the constraint checks | the plan and the statement ask for input, decisions, checks and outcome per day |
| 23 | `F` reports `components_skipped`. The `max stack depth` counter of B was dropped | B has no recursion, so the depth is always 1; the plan item had no meaning |
| 24 | `greedy_count` (C) and the knapsack walk-back (A) no longer rebuild `set(chosen)` inside a loop | it made them quadratic (1.7 times slower at n=1600, 3.7 times at n=6400) |
| 25 | The harness stops a run after 5 minutes and records DNF; the `note` column holds the counters one by one | the old harness only labelled a finished run |
| 26 | The edit-distance sizes are capped at the longest real report; `cover_k_hard` (cubic graphs, k one below the minimum) and `huffman_alphabet` were added | the old sizes asked for more than the data holds; the real cover cases cannot show exponential growth; Huffman's heap work depends on the alphabet |
| 27 | `fit.py` uses t values for 1 to 30 degrees of freedom and refuses times of 0 | the old table used 1.96 above 10 degrees of freedom |
| 28 | `tables.py` and `sample_outputs.py` were added | the submission list asks for comparison tables and sample outputs |
| 29 | The vertex-cover solver in H shrinks the cover until no smaller one exists and reports `cover_minimal` | `sensor_k` is only an upper bound on the master data (case 23-18: k = 6, minimum 5) |
| 30 | `run_e.py` and `run_f.py` run the experiments named in the committed predictions (E-1 to E-5, F-2); the older E experiments stay as extras without a prediction | the first scripts did not run the predicted experiments |
| 31 | `tables.py` and `plots.py` skip the campaign rows | the campaign rows have a tier letter as size and crashed the fits |
| 32 | The master CSV files are not committed; `data/master/` holds only `README.txt`, `VERSION.txt` and `CHECKSUMS.txt`, and `.gitignore` excludes `*.csv` there | the files add up to about 290 MB, with single files up to 82 MB |
