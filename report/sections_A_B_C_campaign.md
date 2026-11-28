<!--
Report sections written by Anamta Tariq (24I-0103, B): section 4 (system design), section 5 (modules A, B, C)
and section 8 (campaign results), numbered as in report/REPORT_OUTLINE.md.
Every number comes from results/results.csv, from the campaign code (python -m src.campaign.cli) or from
src/experiments/fit.py applied to the medians in results/results.csv. Nothing is typed in from memory.
-->

# 4. System design with the data-flow diagram

## 4.1 Overview

The system plays a seven-day relief campaign on one case of the dataset. Each day it chooses a route to a target (module B), the load of the truck (module A), the rescue windows that are staffed (module C) and the order in which emergency alarms are released (module D). Every module has a primary algorithm and a baseline with the same interface, so the campaign can run the same case twice and report the difference. The code is in `src/campaign/` (`calendar.py`, `coordinator.py`, `cli.py`) and uses `src/modules/a_inventory.py`, `b_routes.py`, `c_scheduling.py` and `d_queue.py`.

![Figure 1. Data flow of the campaign system](figures/data_flow.png)

*Figure 1. Data flow of the campaign system. The primary and the baseline run follow the same path; only the algorithm inside each module changes.*

## 4.2 Data flow step by step

1. **Loading.** `loader.load_auto` reads either the master CSV folder or `cases.xlsx`; `get_case` returns one case as a dictionary with its crates, locations, roads, road waves, rescue windows and alarms.
2. **Validation.** `validation.check_case` checks the case before any module runs. A fatal problem makes every day `INVALID_INPUT` and no module is run on the case. Warnings (rows that the modules skip) are copied into every day record.
3. **Calendar.** `calendar.py` holds the seven days as plain data: event, closed wave, target column, storm factor, penalty rule, value multipliers, extra alarms and whether the truck is loaded. Changes are per day: each day starts again from the base case, except that days 6 and 7 close all waves together (reading recorded in `CHANGES.md`).
4. **Day rules applied by the coordinator.** Storm minutes become ceil(1.5 x minutes); on the dangerous-area day every penalty of 2 or more is doubled; crate values are multiplied by category on days 2, 3 and 5; one extra alarm (priority 9 on day 2, priority 10 on day 5) is added at tick 0; a rescue window is unavailable on a day if `(window_id + day) mod 5 = 0`; day 7 is a one-way evacuation with no loading.
5. **Modules in a fixed order.** B first. If the target is reachable (`status == OK`), module A loads the truck on loading days; if not, the trip is skipped and nothing is loaded. Modules C and D do not depend on the trip and always run.
6. **Constraint checks.** After each module the coordinator calls that module's `check_invariants`: the route uses only open roads; the load is within capacity and no crate is loaded twice; staffed windows do not overlap and none is unavailable; one alarm is released per tick in urgency order. A failed check is written into the day record and counted as an error.
7. **Output.** One record per day holds the input (closed roads, target), the decisions (route, loaded crates, staffed windows, first alarms released), the checks and the outcome. `cli.py` prints the table, and with `--baseline` it also runs the baseline and prints the difference. `src/experiments/sample_outputs.py` writes the five sample files in `results/sample_outputs/`, and `run_campaign.py` times the same function and appends rows to `results/results.csv`.

## 4.3 Design decisions

- **One interface for primary and baseline.** Each module offers `solve_primary(part, ops)`, `solve_baseline(part, ops)` and `check_invariants(part, result)`. The optional `ops` argument is a counter dictionary filled by `src/common/counters.count`, so the experiments report operation counts next to times without changing the algorithms.
- **Own data structures.** Sorting (`merge_sort`) and the binary heap (`MinHeap`) are the project's own code in `src/common/`; the modules use no library sort or heap.
- **Fixed tie rules** (written in the module headers so that results can be repeated): greedy by ratio sorts by value/weight descending and then by crate id; the cheapest route uses the heap key (cost, location) and a parent changes only on a strictly smaller cost; windows are sorted by finish time and then by window id; windows that only touch (finish equal to start) are compatible.
- **Malformed rows are skipped, not fatal.** The modules drop a crate with a missing or negative weight or value and a road to a missing location instead of crashing, and the validation layer reports them as warnings.

# 5. Modules A, B and C

All timings are medians of 5 runs after a discarded warm-up; the interquartile range (IQR) is in `results/results.csv`, and loading the data is excluded. Growth fits (slope of log time against log size, 95% confidence interval, R^2) were computed with `src/experiments/fit.py` from the median times in `results/results.csv`. Every growth claim uses 5 sizes, spaced geometrically. Timings below about 1 ms are close to the timer noise and are marked as such.

## 5.1 Module A: relief inventory (0/1 knapsack)

**Problem.** Choose crates to load so that the total weight does not exceed the truck capacity W and the total value is as large as possible. A crate is taken whole or not at all.

**Primary: dynamic programming.** `best[w]` holds the best value for capacity w. For each crate the table is filled from w = W down to the crate weight, and a bit row records whether the crate was taken, so the chosen set is recovered by walking back. Time and counted table cells are O(n W), and the stored bit rows take O(n W) bytes. Crates heavier than W are removed first.

**Baseline: greedy by value/weight.** Crates are sorted by value/weight (exact integer cross-multiplication, no floating point) and each crate is taken if it still fits. Time is O(n log n). It is a good rule of thumb but not optimal for a 0/1 problem.

**Experiment.** Pooled crates from all cases, n = 100, 200, 400, 800, 1600, with capacity equal to 0.35 times the total weight of the first n crates (W = 359 at n = 100 and 5,810 at n = 1600).

| n | DP time | Greedy time | DP table cells | DP memory (bytes) | Greedy memory (bytes) | Value of greedy / value of DP |
|---|---|---|---|---|---|---|
| 100 | 6.7 ms | 1.4 ms | 34,973 | 60,836 | 3,584 | 1.0000 |
| 200 | 40.9 ms | 2.1 ms | 148,057 | 200,296 | 6,808 | 0.9989 |
| 400 | 105.3 ms | 4.7 ms | 581,418 | 684,380 | 13,244 | 0.9995 |
| 800 | 704.5 ms | 24.5 ms | 2,341,210 | 2,548,760 | 26,844 | 0.9998 |
| 1600 | 3.441 s | 29.1 ms | 9,280,998 | 9,694,580 | 55,420 | 1.0000 |

*Table 5.1. Module A on pooled crates. Times, cells and memory come from `results/results.csv`; the value ratio comes from running both algorithms on the same instances and is not stored in the CSV.*

**Growth.** The DP time grows with exponent 2.21 (95% interval +/- 0.36, R^2 = 0.992), which agrees with n x W when W is proportional to n. The counted cells grow 265 times from n = 100 to n = 1600 (a factor 16 in n), again close to the square. Greedy time grows with exponent 1.23 (+/- 0.57, R^2 = 0.941). That fit is weaker because the times are only 1 to 30 ms and the last step (24.5 ms to 29.1 ms) is small next to the earlier steps (the IQR at n = 800 is 4.5 ms). The data are consistent with n log n but too noisy to separate it from a straight line.

**Quality.** The greedy load was within 0.11% of the optimum at every size and exactly optimal at n = 100 and n = 1600. At n = 1600 the DP is about 118 times slower (3.441 s against 29.1 ms) and uses about 175 times more memory (9.69 MB against 55 KB). The DP pays off where greedy fails, as in the difficult scenario of section 8.4 (trap 47), where greedy loads 110 and the DP loads 184.

**Predictions against results** (`prediction_log.md`, entry Anamta-1). Correct: the number of cells (within 3%), DP time at n = 800 and n = 1600 (0.70 s and 3.44 s against 1 s and 4 s predicted) and the value ratio. Wrong: greedy time at n = 1600 (29 ms against 10 ms predicted) and the growth per doubling (average 4.8 times, a little above the predicted 3.5 to 4.5).

## 5.2 Module B: route planning

**Problem.** Find the cheapest route from the base (location 0) to the target of the day. The cost of a step u to v is the road minutes plus the penalty of the destination v. Closed roads are left out. The module also reports the reachable locations and the route with the fewest roads.

**Primary: Dijkstra with an own binary heap, plus BFS.** Dijkstra gives the cheapest route in O((V + E) log V); BFS gives reachability and the fewest-roads route in O(V + E). The two routes can differ: on case 14-44 day 1 the cheapest route costs 181 and the fewest-roads route costs 217 (section 8).

**Baseline: Bellman-Ford** with early stop (it stops when a full pass changes nothing). The worst case is O(V E); on sparse graphs the number of passes is small.

**Experiment.** Synthetic connected graphs (a random spanning tree plus 20% extra roads, seed 14) with V = 250, 500, 1000, 2000, 4000 locations, source 0, target V - 1, no closed roads. Each timed call builds the adjacency lists first (sorting every neighbour list), so the times include that cost for all three algorithms.

| V | Dijkstra + BFS | Bellman-Ford | BFS only | Bellman-Ford edges examined | Dijkstra + BFS counted operations |
|---|---|---|---|---|---|
| 250 | 7.0 ms | 5.7 ms | 3.4 ms | 2,169 | 7,985 |
| 500 | 15.9 ms | 15.5 ms | 4.1 ms | 11,055 | 18,336 |
| 1000 | 35.4 ms | 26.7 ms | 9.0 ms | 16,275 | 40,395 |
| 2000 | 69.2 ms | 36.4 ms | 19.8 ms | 30,025 | 89,550 |
| 4000 | 130.0 ms | 203.3 ms | 58.6 ms | 80,601 | 196,452 |

*Table 5.2. Module B on synthetic graphs (`results/results.csv`).*

**Growth.** Dijkstra + BFS grows with exponent 1.06 (+/- 0.12, R^2 = 0.996), consistent with (V + E) log V on a graph with E proportional to V. Bellman-Ford has exponent 1.15 (+/- 0.58, R^2 = 0.930) and BFS alone 1.05 (+/- 0.42, R^2 = 0.956). The weaker fits of these two come from timer noise: the Bellman-Ford IQR is 23 ms at V = 2000 (64% of its median) and 42 ms at V = 4000, so the order of the two weighted algorithms at V = 4000 is not certain.

**Observations.** Bellman-Ford with early stop was as fast as or faster than Dijkstra up to V = 2000, because on these sparse random graphs it needed only about 6 to 8 passes (edges examined divided by the 9,596 directed edges gives 8.4 passes at V = 4000 and 6.3 at V = 2000). At V = 4000 Dijkstra was faster (130 ms against 203 ms) although it counted more operations, so counted operations and time did not agree there; the cost of one counted operation differs between the two algorithms. The graph building dominates the BFS-only time (58.6 ms at V = 4000 for 21,596 counted operations). The primary is chosen for its better worst case (O((V + E) log V) against O(V E)) and because it also gives the fewest-roads route; on sparse graphs the baseline is competitive.

**Predictions against results** (entry Anamta-2). Correct: BFS alone was the fastest, the weighted algorithms were within a factor 2 at every size, Dijkstra did not win at V <= 1000, and Dijkstra + BFS at V = 4000 was inside the predicted range. Wrong: BFS time (58.6 ms against 5 ms predicted, because the graph building was forgotten), Bellman-Ford time at V = 4000 (203 ms against 60 ms), the number of Bellman-Ford passes (6 to 8 against 10 to 40 predicted) and the order of the two weighted algorithms at V = 4000.

## 5.3 Module C: rescue scheduling (interval scheduling)

**Problem.** Rescue windows have a start, a finish and a value. Staffed windows must not overlap (windows that only touch are allowed). The project asks for two different answers, reported separately: the **largest count** of windows and the **largest total value**.

**Primary.** (1) Greedy by earliest finish gives the largest count in O(n log n). (2) A weighted DP gives the largest value: windows are sorted by finish, a binary search finds the last compatible window for each, and `dp[i] = max(dp[i-1], value[i] + dp[p[i]])`; the time is O(n log n) and the table has n cells. The two schedules are different, so the output reports the count and value of each.

**Baselines.** Greedy by value (take the most valuable window that does not clash) is the rule of thumb; its conflict checks against the windows already taken add O(n k) for k windows taken. Brute force (all subsets) is O(2^n) and is used only for small sizes.

**Experiment 1: n = 100 to 1600 pooled windows** (primary against greedy by value).

| n | DP + greedy time | Greedy by value time | Value of greedy by value / value of DP | Items examined (primary / greedy by value) |
|---|---|---|---|---|
| 100 | 2.0 ms | 1.5 ms | 0.998 | 633 / 603 |
| 200 | 4.7 ms | 3.5 ms | 0.896 | 1,461 / 1,258 |
| 400 | 11.1 ms | 7.5 ms | 0.824 | 3,302 / 3,574 |
| 800 | 27.4 ms | 12.0 ms | 0.747 | 7,403 / 9,659 |
| 1600 | 51.2 ms | 41.6 ms | 0.707 | 16,414 / 32,900 |

*Table 5.3. Module C, n = 100 to 1600. Times and items examined come from `results/results.csv`; the value ratio was computed by running both algorithms on the same instances.*

**Experiment 2: brute force against the primary, n = 8 to 16.**

| n | Brute force | Primary | Subsets evaluated |
|---|---|---|---|
| 8 | 0.75 ms | 0.69 ms | 200 |
| 10 | 1.21 ms | 0.57 ms | 445 |
| 12 | 2.84 ms | 0.96 ms | 865 |
| 14 | 4.79 ms | 0.84 ms | 1,877 |
| 16 | 8.42 ms | 0.86 ms | 3,203 |

*Table 5.4. Module C, brute force. The primary times here are below 1 ms and close to the timer noise (the R^2 of a fit is only 0.40), so only the brute-force trend is interpreted.*

**Growth.** The DP + greedy primary grows with exponent 1.19 (+/- 0.12, R^2 = 0.997) and greedy by value with 1.14 (+/- 0.28, R^2 = 0.983); both are consistent with n log n. The items examined by greedy by value grow faster than those of the primary (log-log slope about 1.44 against about 1.17 between n = 100 and n = 1600), because of the conflict checks. Brute force grows exponentially with base 1.36 per added window (log slope 0.311 +/- 0.050, R^2 = 0.993) and the counted subsets with base 1.42 (R^2 = 0.996). The base is far below 2 because overlapping windows cut the search. With only 5 sizes up to n = 16 this describes the measured range and is not a proof for larger n.

**Quality.** Greedy by value is faster by a factor of only 1.2 at n = 1600 but loses more and more value as n grows (0.998 at n = 100 and 0.707 at n = 1600). The weighted DP is the better choice whenever value matters.

**Predictions against results** (entry Anamta-3). Correct: greedy by value was the faster algorithm at all sizes, both growth exponents were in the predicted range 1.0 to 1.3, the value ratio at n = 1600 was inside the predicted range, and the brute-force time at n = 16 was inside the predicted tolerance. Wrong: the absolute times at n = 1600 (51 ms against 25 ms predicted and 41.6 ms against 12 ms) and the brute-force growth per two added windows (1.6 to 2.3 times against 3 to 4 predicted).

# 8. Campaign results

## 8.1 Method

Five cases were played over seven days, once with the primary run (Dijkstra + BFS, knapsack DP, weighted interval DP + greedy, heap) and once with the baseline run (Bellman-Ford, greedy load, greedy-by-value windows, linear-scan queue) on identical days. The cases are two of tier S, one of tier M, one of tier L (1,014 crates and 770 locations) and the trap case 47. The complete decisions of each day (route, loaded crates, windows, first alarms, checks, outcome) are in `results/sample_outputs/campaign_<case>.txt`, produced with

    python -m src.campaign.cli --case 14-47 --baseline

| Case | Tier | Capacity | Crates | Locations | Roads | Windows | Alarms | Scenario |
|---|---|---|---|---|---|---|---|---|
| 14-04 | S | 36 | 11 | 9 | 8 | 10 | 22 | 5 |
| 14-14 | S | 46 | 10 | 8 | 11 | 17 | 29 | 3 |
| 14-24 | M | 613 | 196 | 95 | 107 | 226 | 846 | 1 |
| 14-44 | L | 4666 | 1014 | 770 | 1079 | 1079 | 4267 | 3 |
| 14-47 | X | 32 | 12 | 1351 | 1646 | 2364 | 4537 | 6 |

*Table 8.1. The five cases: sizes, truck capacity and scenario number.*

For every day the CLI prints the input (closed roads and target), the decisions, the constraints that were checked and the outcome. The per-day tables below list the closed roads, the route cost, the value loaded, the value of the staffed windows and the number of windows staffed, each as primary / baseline, and the cost of the fewest-roads route found by BFS.

## 8.2 Per-day results

### Case 14-04 (tier S)

| Day | Event | Closed roads | Route (primary / baseline cost) | Load value (primary / baseline) | Window value (primary / baseline) | Windows staffed (primary / baseline) | Fewest-roads route cost |
|---|---|---|---|---|---|---|---|
| 1 | Normal | 0 | 76 / 76 | 431 / 431 | 192 / 183 | 3 / 3 | 76 |
| 2 | Storm | 1 | 90 / 90 | 472 / 468 | 205 / 160 | 3 / 3 | 90 |
| 3 | Food shortage | 1 | 180 / 180 | 500 / 500 | 149 / 149 | 3 / 3 | 180 |
| 4 | Dangerous area | 1 | 78 / 78 | 431 / 431 | 196 / 196 | 4 / 4 | 78 |
| 5 | Medical emergency | 1 | 60 / 60 | 579 / 579 | 205 / 205 | 4 / 3 | 60 |
| 6 | Flood | 5 | NO_ROUTE | - / - | 192 / 183 | 3 / 3 | - |
| 7 | Evacuation | 5 | NO_ROUTE | - / - | 205 / 160 | 3 / 3 | - |

### Case 14-14 (tier S)

| Day | Event | Closed roads | Route (primary / baseline cost) | Load value (primary / baseline) | Window value (primary / baseline) | Windows staffed (primary / baseline) | Fewest-roads route cost |
|---|---|---|---|---|---|---|---|
| 1 | Normal | 0 | 40 / 40 | 463 / 431 | 394 / 376 | 8 / 7 | 48 |
| 2 | Storm | 1 | 30 / 30 | 689 / 678 | 437 / 437 | 9 / 9 | 30 |
| 3 | Food shortage | 2 | 92 / 92 | 547 / 515 | 351 / 314 | 6 / 5 | 92 |
| 4 | Dangerous area | 1 | 46 / 46 | 463 / 431 | 295 / 234 | 7 / 5 | 54 |
| 5 | Medical emergency | 1 | 20 / 20 | 653 / 645 | 275 / 275 | 6 / 5 | 20 |
| 6 | Flood | 5 | NO_ROUTE | - / - | 394 / 376 | 8 / 7 | - |
| 7 | Evacuation | 5 | 48 / 48 | - / - | 437 / 437 | 9 / 9 | 48 |

### Case 14-24 (tier M)

| Day | Event | Closed roads | Route (primary / baseline cost) | Load value (primary / baseline) | Window value (primary / baseline) | Windows staffed (primary / baseline) | Fewest-roads route cost |
|---|---|---|---|---|---|---|---|
| 1 | Normal | 0 | 217 / 217 | 7075 / 7064 | 1170 / 838 | 17 / 12 | 217 |
| 2 | Storm | 15 | NO_ROUTE | - / - | 1165 / 716 | 18 / 10 | - |
| 3 | Food shortage | 9 | 312 / 312 | 10660 / 10657 | 1169 / 777 | 18 / 10 | 312 |
| 4 | Dangerous area | 12 | 233 / 233 | 7075 / 7064 | 1224 / 786 | 17 / 10 | 233 |
| 5 | Medical emergency | 17 | 344 / 344 | 9119 / 9119 | 1204 / 858 | 17 / 12 | 344 |
| 6 | Flood | 53 | NO_ROUTE | - / - | 1170 / 838 | 17 / 12 | - |
| 7 | Evacuation | 53 | NO_ROUTE | - / - | 1165 / 716 | 18 / 10 | - |

### Case 14-44 (tier L)

| Day | Event | Closed roads | Route (primary / baseline cost) | Load value (primary / baseline) | Window value (primary / baseline) | Windows staffed (primary / baseline) | Fewest-roads route cost |
|---|---|---|---|---|---|---|---|
| 1 | Normal | 0 | 181 / 181 | 40468 / 40466 | 1448 / 922 | 21 / 10 | 217 |
| 2 | Storm | 229 | 457 / 457 | 49547 / 49538 | 1441 / 887 | 18 / 9 | 585 |
| 3 | Food shortage | 232 | 226 / 226 | 49758 / 49754 | 1464 / 888 | 21 / 10 | 226 |
| 4 | Dangerous area | 78 | 229 / 229 | 40468 / 40466 | 1510 / 873 | 20 / 10 | 233 |
| 5 | Medical emergency | 229 | 309 / 309 | 61600 / 61599 | 1547 / 887 | 19 / 9 | 395 |
| 6 | Flood | 539 | NO_ROUTE | - / - | 1448 / 922 | 21 / 10 | - |
| 7 | Evacuation | 539 | NO_ROUTE | - / - | 1441 / 887 | 18 / 9 | - |

### Case 14-47 (trap case)

| Day | Event | Closed roads | Route (primary / baseline cost) | Load value (primary / baseline) | Window value (primary / baseline) | Windows staffed (primary / baseline) | Fewest-roads route cost |
|---|---|---|---|---|---|---|---|
| 1 | Normal | 0 | 250 / 250 | 184 / 110 | 3067 / 1356 | 53 / 16 | 250 |
| 2 | Storm | 373 | 392 / 392 | 184 / 128 | 2990 / 1470 | 52 / 19 | 392 |
| 3 | Food shortage | 271 | NO_ROUTE | - / - | 3061 / 1480 | 50 / 18 | - |
| 4 | Dangerous area | 143 | 342 / 342 | 184 / 110 | 3165 / 1616 | 51 / 21 | 359 |
| 5 | Medical emergency | 373 | 266 / 266 | 184 / 110 | 3088 / 1538 | 51 / 19 | 266 |
| 6 | Flood | 787 | NO_ROUTE | - / - | 3067 / 1356 | 53 / 16 | - |
| 7 | Evacuation | 787 | NO_ROUTE | - / - | 2990 / 1470 | 52 / 19 | - |

*Tables 8.2 to 8.6. Seven days of the five cases. "-" means no value: no route (`NO_ROUTE`) or, on day 7, no loading.*

## 8.3 Summary and difference between primary and baseline

| Case | Tier | Days with a route (of 7) | Total load value (primary / baseline) | Total window value (primary / baseline) |
|---|---|---|---|---|
| 14-04 | S | 5 | 2413 / 2409 | 1344 / 1236 |
| 14-14 | S | 6 | 2815 / 2700 | 2583 / 2449 |
| 14-24 | M | 4 | 33929 / 33904 | 8267 / 5529 |
| 14-44 | L | 5 | 241841 / 241823 | 10299 / 6266 |
| 14-47 | X | 4 | 736 / 458 | 21428 / 10286 |

*Table 8.7. Weekly totals: the load over the days with a route, the window value over all seven days. The load totals agree with the campaign rows of `results/results.csv`.*

- **Constraint checks.** Every constraint check passed on every day of the five cases, in both runs: the route uses only open roads, the load is within capacity with no crate twice, staffed windows do not overlap and none is unavailable, and one alarm is released per tick in urgency order. The number of invariant errors was 0 in all ten runs.
- **Route.** The primary and the baseline found the same route cost on every day (both are exact). The target was unreachable (`NO_ROUTE`) on days 6 and 7 of cases 14-04, 14-24, 14-44 and 14-47, on day 6 of case 14-14, on day 2 of 14-24 and on day 3 of 14-47. On 14-14 day 7 the target is reachable but nothing is loaded by design. On the larger cases the cheapest route and the fewest-roads route differ (case 14-44 day 1: 181 and 217; day 2: 457 and 585).
- **Load.** The primary loaded at least as much as the baseline on every day. The weekly difference is small on the larger cases (+18 units on 14-44, 0.007%) and larger on a small case (+115 on 14-14), and it is largest on the trap case (736 against 458).
- **Windows.** The largest value of the primary was higher than that of the baseline on all five cases, and the gap grows with the case size (21,428 against 10,286 on trap 47, 10,299 against 6,266 on 14-44, 8,267 against 5,529 on 14-24). The largest count of the primary was equal to or higher than the baseline's number of windows, and clearly higher on the larger cases.
- **Alarm queue (module D).** The largest backlog and the mean wait are the same in the primary and the baseline, because they depend on the alarms and not on the queue structure. The two queues differ only in cost, which is measured in the experiments of module D.
- **Run time.** Median time of a full campaign (primary / baseline): 14-04 7.6 ms / 6.8 ms, 14-14 11.5 ms / 10.4 ms, 14-24 0.320 s / 0.239 s, 14-44 5.30 s / 5.96 s, 14-47 3.29 s / 5.04 s (`results/results.csv`). The IQR is 0.35 s and 0.53 s on 14-44 and 2.24 s for the primary on 14-47, so the order of the two run times on those cases is not certain.

## 8.4 The difficult scenario: trap 47

Case 47 is the best-looking-crate trap of the project: 12 crates and a capacity of 32, with one tiny crate that has the best value per kg and two crates that each fill half the truck. Greedy by value/weight takes the tiny crate first and cannot complete the best combination, so it reaches 110 of the best 184 on the base day. The DP finds the best combination: it loads 184 on days 1, 2, 4 and 5, while the greedy baseline loads 110, 128, 110 and 110 on the same days (the DP is 67% higher on days 1, 4 and 5). Over the week this gives 736 against 458.

The case also has a cut-off target: on days 3, 6 and 7 the target is unreachable (`NO_ROUTE`) with 271, 787 and 787 of 1,646 roads closed, so the trip is skipped and nothing is loaded. The checks still pass on those days because modules C and D do not need the trip. The route cost was identical in both runs, so the difference on this case is in the load and in the windows (the primary staffed 53, 52, 50, 51, 51, 53 and 52 windows on the seven days, the baseline 16, 19, 18, 21, 19, 16 and 19).

## 8.5 Limitations

- **The days are independent.** Every day starts again from the base case, as the reading in `CHANGES.md` states. A day on which the trip is skipped does not carry its load forward, and the crates loaded on one day are not removed from the stock of the next. A real campaign needs this link; with it the days would have to be planned together, which is a harder problem.
- **Events never act together.** Wave closures are per day (except days 6 and 7), so two events do not add up on one day.
- **The alarm queues cannot be told apart in the campaign output.** The backlog and mean wait are the same for the heap and the linear scan; only the run time differs.
- **Run-time measurements include validation and route building but not data loading,** and the noise on the large cases (IQR up to 2.24 s) limits what can be said about the order of the primary and baseline run times there.
- **Only five cases are reported.** The other 45 cases can be played with the same command, but their results are not in this report.
