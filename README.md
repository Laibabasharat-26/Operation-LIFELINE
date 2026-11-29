# LIFELINE: Algorithmic Relief-Command Engine (Phase 2)

Design and Analysis of Algorithms, FAST-NUCES Islamabad.
Group: Laiba (24I-2041), Anamta Tariq (24I-0103), Imtishal Haq (24I-2556). Section B. Group seed 14.

## Setup

```
pip install -r requirements.txt
```
Python 3.10 or newer. Libraries (documented as the statement requires): `openpyxl` reads `cases.xlsx`; `matplotlib` draws plots;
`csv`, `statistics`, `time`, `tracemalloc` and a seeded `random` (synthetic graphs only) come with Python.
Every algorithm in `src/` is our own code: sorting is our `merge_sort` (`ordered`), queues are our `min_heap`. `sorted`, `.sort`, `heapq`
and `bisect` are not used in `src/modules`, `src/common` and `src/campaign`; `tests/unit/test_rules.py` fails if they appear. The only
exception is the output check of module D, which replays the queue with `heapq` and is labelled as a check. Python big-int multiplication is
used only to verify Karatsuba in the tests, and `plots.py` uses `sorted` for drawing only.

AI assistance: the group used Claude (Anthropic) for the commit plan, drafts of tests and experiment scripts, fixes to `tables.py`, `plots.py`, `run_e.py` and `run_f.py`, the diagnosis of the failing vertex-cover test on the master data (case 23-18), the filling of the missing result blocks for modules D, E and F in `prediction_log.md` from the member's own run output, and drafts of the report text. Each member read and ran the files she or he pushed and checked the report numbers against `results/` and the prediction log. The predictions were written and committed by the members before their runs. The course rule applies: each member remains responsible for every submitted line.

## Data

The master dataset (Kaggle `memoshine/lifeline-master-dataset`, 3,622 cases) is not stored in git because the CSV files add up to about 290 MB. Put the CSV files into `data/master/` (see `data/master/README.txt`). `data/master/CHECKSUMS.txt` holds the SHA-256 of each file and `data/master/VERSION.txt` the version we used. Without the CSV files the code falls back to our own `data/cases.xlsx` from Phase 1 (50 cases), and the tests that need the master skip or use that file.

## Run (one command)

```
python -m src.campaign.cli --case <case id> --baseline
```
`--list` shows the case ids, `--days N` plays the first N days (default 7), `--brief` prints one line per day, and `--data data/master` or
`--data data/cases.xlsx` chooses the data. For every day the output shows the input (closed roads, target), the decisions (route, loaded
crates, windows, alarms), the constraint checks with their outcome, and, with `--baseline`, the difference to the baseline run.

Tests (all of them, about a minute):
```
python -m unittest discover -s tests -t . -v
```

Experiments (each module owner writes rows into `results/raw/<name>.csv` with `--out`; the three files are merged into `results/results.csv`; write the prediction first and commit it, see `prediction_log.md`):
```
python -m src.experiments.run_a    (also run_b ... run_i and run_campaign)
python -m src.experiments.plots    (draws every plot into results/plots/)
python -m src.experiments.tables   (comparison tables, growth fits and the machine description into results/tables/)
python -m src.experiments.sample_outputs   (campaign output of five cases into results/sample_outputs/)
```
`--quick` runs only the three smallest sizes and is for smoke tests, not for reported results. `--out file.csv` writes elsewhere.

## Layout

```
src/common      loader, pooling, synthetic graphs, merge sort, min-heap, union-find, counters, validation
src/modules     a_inventory b_routes c_scheduling d_queue e_radio f_network g_chains h_hard i_nearest
src/campaign    calendar (the 7 days), coordinator, cli
src/experiments harness (timing, memory, results.csv), fit (growth fits), plots, tables, sample_outputs, run_a ... run_i, run_campaign
tests           unit, reference (tier S claims, brute force), integration (campaign, loader), fault_injection
results         results.csv, plots, tables, sample_outputs 
docs, report    the team documents, and the report
```

Every module exposes the same four functions: `solve_primary`, `solve_baseline`, `check_invariants`, `run_on_case`.

## Problem definitions (inputs, outputs, objective; n = items, m = events or pattern length, V, E, W as in the statement)

| Module | Primary (complexity) | Baseline | Output / objective |
|---|---|---|---|
| A inventory | 0/1 knapsack DP, O(nW) | greedy by value/weight (exact fractions), O(n log n) | crates of total weight <= W with maximum value |
| B routes | BFS O(V+E) for reach and fewest roads; Dijkstra with our heap, O((V+E) log V) | Bellman-Ford, O(VE) | cheapest route and cost (step cost = minutes + penalty of the destination) or NO_ROUTE |
| C scheduling | greedy earliest finish for the count, O(n log n); weighted DP with binary search for the value, O(n log n) | brute force (small n); greedy by value | pairwise compatible windows (touching allowed), most windows or most value |
| D queue | binary heap, O(m log m) | linear scan, O(m^2) | release order, one alarm per tick: priority desc, tick asc, alarm_id asc |
| E radio | KMP O(n+m); edit distance DP O(nm) with script; Huffman O(k log k) | naive search O(nm); fixed-length code | all start positions; minimum edits and script; minimum-length prefix-free code |
| F network | Kruskal with union-find, O(E log E) | Prim with our heap, O(E log V) | cheapest cable linking every location reachable from the HQ |
| G chains | matrix-chain DP O(n^3); rod-cutting DP O(L^2) | left-to-right order; greedy by price per length (recursion O(2^L) is only a check for tier S) | bracketing with fewest scalar multiplications; best drum cut |
| H hard | DPLL; subset-sum DP O(nT); Held-Karp O(n^2 2^n); vertex-cover branching | brute force; nearest neighbour + 2-opt | assignment or none; selection or none; shortest closed tour; cover of size <= k or none |
| I nearest | closest pair divide and conquer O(n log n); Karatsuba O(n^1.585) | brute force O(n^2); schoolbook O(n^2) | two nearest sites; product of two long numbers |

## What we count (operations, defined as the statement asks)

| Family | Counted as |
|---|---|
| Ordering (merge sort) | `comparisons` = key comparisons; `moves` = elements written to the output list |
| Queues (heap) | `comparisons`, `moves` (a swap counts 2), `queue_ops` = pushes and pops; list baseline: `comparisons` and `shifts` |
| String matching | `char_comparisons`; `table_entries` = failure-table entries built (preprocessing counted in the same run) |
| Map and routes | `nodes_visited`, `edges_examined`, `relaxations`, `queue_ops` |
| Cable layout | `edges_examined`, `find_steps`, `unions`, `queue_ops` |
| Selection and tabulation | `items_examined`, `table_cells`, `splits_tried`, `subsets_evaluated`, `calls`, `limb_multiplications` |
| Hard problems | `search_nodes`, `assignments_tried`, `states`, `distance_checks`, `subsets_evaluated` |

## Measurement method

One discarded warm-up run, then the median of 5 runs with the interquartile range, single thread, data loading excluded
(the instance is built first, only the algorithm is timed). Memory beyond the input is the peak of `tracemalloc` in a separate run.
Operation counts come from one extra counted run. A run over 5 minutes is stopped and recorded as DNF.
The `ops` column of `results.csv` is the sum of all counters of the run; the `note` column lists them one by one. Compare two algorithms
by the counter of their family (table above), because the sum mixes unlike operations.
Hardware and software: Windows 11 (build 26100), Python 3.13, 4 logical processors, one thread. CPU model and RAM: [FILL FROM results/tables/system.txt]. The full description is written by `python -m src.experiments.tables` into `results/tables/system.txt`.

## Recommendation (Problem N)

Written for the lead designer. Each paragraph names the algorithm we would ship, the evidence from our own experiments (the entry of `prediction_log.md` and the table in `results/`), the assumption it depends on, one condition under which it would be wrong, and the measurement that would show that condition has arrived.

**A, inventory.** Ship the knapsack DP. In experiment A the greedy was faster (118 times at 1,600 crates) but lost up to 0.11 percent of value, and on trap case 47 the campaign loaded 736 units with the DP against 458 with the greedy. The DP needs a table of n x W cells (9,280,998 at 1,600 crates), so it assumes the truck capacity stays in the thousands. It would be wrong if W grew to hundreds of thousands, where the table no longer fits in memory. Watch the `table_cells` counter and the `mem_bytes` column of the A rows.

**B, routes.** Ship Dijkstra with the own heap, with BFS for reachability. It was within a factor of 2 of Bellman-Ford at every size and 1.56 times faster at 4,000 locations (experiment B), and unlike Bellman-Ford its cost does not depend on the number of passes. It assumes non-negative step costs, which holds (minutes plus penalty). It would be wrong on small sparse maps, where Bellman-Ford was equal or faster up to 2,000 locations. Time both on the real network with five runs and compare the interquartile ranges.

**C, scheduling.** Ship the weighted interval DP for the value and the earliest-finish greedy for the count. Greedy by value lost 29 percent of the value at 1,600 windows and was only 1.2 times faster (experiment C). It assumes windows can be sorted by finish time once per run. It would be wrong if the DP cost became large relative to the day, which the log-log slope of 1.17 says is unlikely. Watch the value ratio of the baseline on each new batch of windows.

**D, emergency queue.** Ship the binary heap. At 4,000 alarms it took 71.3 ms against 1,068.1 ms for the linear scan, and its fitted exponent was 1.12 against 1.99 (experiment D-1). It assumes the queue holds hundreds of alarms or more at once. It would be wrong if the queue never held more than about 250 alarms, where the gap was 1.6 times and inside the noise. Measure the live queue length with the same harness.

**E, radio logs.** Ship KMP for phrase search, Huffman with the fixed-length code as a fallback, and the edit-distance table with a length cap. KMP equalled naive search on ordinary text (500,636 against 504,054 comparisons at 80,000 symbols) and made 6.75 times fewer comparisons on the trap log (experiments E-1 and E-2). Huffman was 32.9 to 100.0 percent of the fixed length on study 6 logs and 75.9 to 98.6 percent on study 3 (E-5). Edit distance fills n x m cells, 972,196 cells in 669.0 ms (E-3). KMP assumes logs can contain long repeated stretches. Huffman would be wrong on a log with near uniform symbol use, where it equals the fixed code (100.0 percent at 4 symbols) and adds the cost of the code table. Edit distance would be wrong for reports of several thousand symbols. Measure comparisons per symbol, the Huffman share per log type, and the time of the longest report.

**F, network.** Ship Prim with the heap on dense maps and Kruskal on small ones, and measure both on the real network before fixing the choice. Prim was faster by 1.26 to 1.41 times from 1,000 locations and by 2.59 times at 9.9 roads per location, but Kruskal was faster at 250 locations and the two were close on sparse graphs (experiments F-1 and F-2). The choice assumes more than about 500 locations or many roads per location. It would be wrong if the real network stays small and sparse. Compare both on the real network with five runs and their interquartile ranges.

**G, chains and cuts.** Ship the rod-cutting DP for the drum and the matrix-chain DP for the pipeline. The drum DP was faster than the greedy at every size (1.7 times at L = 1,983) and is the only one that is optimal (experiment G-3). The chain DP took 1.94 s at 400 matrices and grows about 8 times per doubling (G-1). They assume chains of a few hundred matrices and drums of a few thousand units. The chain DP would be wrong for chains of several thousand matrices. Watch the `splits_tried` counter.

**H, hard planning.** Ship DPLL, the subset-sum DP, Held-Karp up to 15 sites with nearest neighbour and 2-opt above that, and vertex-cover branching with its node budget. Held-Karp's states matched the formula exactly and took 72.5 ms at 13 sites, and 2-opt was 72 times faster (H-4). The real cover cases are planted and ran in under 1 ms, but on cubic graphs the search nodes grew by about 1.34 per unit of k (H-5, H-6). The tour rule assumes 15 sites or fewer where an exact tour matters. It would be wrong if tours of 16 or more sites needed to be exact. Time Held-Karp at 14 and 15 sites, and watch the `search_nodes` counter against the budget of 200,000.

**I, nearest sites and long numbers.** Ship closest pair by divide and conquer and Karatsuba. Divide and conquer was 38.7 times faster than brute force at 1,600 sites, and Karatsuba 5.7 times faster than schoolbook at 16,000 digits and already 1.65 times faster at 1,000 digits (I-1 and I-2). They assume thousands of sites and digits. Karatsuba would not pay off for numbers below its cutoff of 16 limbs (64 digits). Watch the limb multiplications of the two algorithms on the real numbers.

The numbers of A, B, C, G, H and I are from the runs in `prediction_log.md` and must be checked against `results/tables/` after the merged run.

**The three failure modes of the whole engine that worry us most.**

1. The alarm backlog. The queue releases one alarm per tick, so a burst builds a long wait however fast the heap is. On the Phase 1 trap case 14-47 the largest backlog was 1,322 alarms and the mean wait 672.39 ticks. The module orders alarms correctly but cannot shorten the queue.
2. Independent days. A skipped day (target cut off, as on days 3, 6 and 7 of case 14-47) does not carry its load or alarms to the next day, so the plan loses work that a real operation would keep.
3. Exact solvers at the edge of their size. Held-Karp stops at 15 sites, vertex-cover branching has a node budget, and the edit-distance and subset-sum tables grow with the product of their inputs. A larger case turns them into a heuristic or a memory failure, and the campaign does not yet warn about it.

## Known limitations

Facts about the code as it stands.

- The tests and the experiments of modules D, E and F were run on the master dataset. Results of other modules that still used `data/cases.xlsx` are marked in the report; its reference claims come from our own Phase 1 generator. They show consistency, not correctness. Tests and experiments choose cases by list position, which must be checked on the master order.
- Held-Karp is exact up to 15 sites. In `cases.xlsx`, 15 of the 20 tier M cases are solved exactly; the other 5 (16 sites) and all tier L and X cases use nearest neighbour + 2-opt, reported with `tour_exact: False`.
- The vertex-cover search has a node budget of 200000. The real cases are planted and need only a few nodes, so the budget path is exercised only by the synthetic cubic graphs in `run_h.py` and by the tests. On the master, the claimed k is only an upper bound (case 23-18: k = 6, minimum 5), so the search shrinks the cover until no smaller one exists.
- DPLL, the subset-sum DP (memory O(n T)) and the edit-distance DP (memory O(n m), Python lists) are meant for the sizes of the cases, not for much larger ones.
- Bellman-Ford with an early stop is faster than Dijkstra on some random graphs in Python, so the cheaper algorithm depends on the graph (see the B experiment).
- Equal-cost routes: Dijkstra returns the first route found with heap key (cost, location). The statement's tie rule is pinned by a test, but a different reading would change the route, not the cost.
- The campaign treats each day independently: a skipped day (target unreachable) does not carry its load or its alarms to the next day.
- The largest window count and the largest window value come from two different schedules.
- Karatsuba works on limbs of 4 digits (base 10000), so its multiplication counter counts limb products, not digit products.
- Timings are for single-threaded Python on one machine; times below about 1 ms are close to timer noise. The edit-distance sizes stop at the longest real report (986 symbols on the master).
- The statement's open points and every change after the proposal are in `CHANGES.md`.
