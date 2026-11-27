# Prediction log

Rules: write the entry BEFORE the run, commit it, then run, then fill in the "after the run" part.
Do not change the "before" part afterwards. An empty or vague log caps the whole project at 40%.
Use your own numbers and your own reasoning: these entries are judged on honesty, not on being right.

Template (copy it for every experiment round):

```
## Entry N: <module and experiment>   (<name>, <date and time>)
Experiment: what is run, which sizes, which instances
Expected winner: which algorithm and why
Prediction: a number with a tolerance, e.g. "Dijkstra at V=4000 takes 40 ms +/- 50%"
Reasoning: the complexity and the data property behind the guess
--- after the run ---
Result: what we measured
What I got wrong and why:
```

(No entries yet. Add Entry 1 before the first experiment run.)

## Entry G-1: G chain_length   (Laiba, 27/11/2026 3:17pm)
Experiment: chain DP vs left-to-right on pooled pipeline dimensions, 25, 50, 100, 200, 400 matrices
Expected winner: left-to-right at every size.
Prediction: each time n doubles, the chain DP time multiplies by 8 (+/- 40%) and left-to-right by 2 (+/- 60%, it is so fast that timer noise matters). The DP at n = 400 takes about 1 second (between 0.5 and 3 seconds). At n = 400 the DP is at least 1,000 times slower than left-to-right.
Reasoning: the DP tries every split point for every pair of positions, so it is O(n^3) and 2^3 = 8 per doubling. Going from 25 to 400 is 16 times larger, so about 16^3 = 4096 times more work. At n = 400 it does about n^3 / 6 = 10.7 million inner steps, while left-to-right walks the chain once, 400 steps. Python overhead and memory will blur the ratios, which is why the tolerances are wide.
--- after the run ---
Result: Chain DP took 0.88, 3.9, 24.7, 196 and 1943 ms for 25, 50, 100, 200 and 400 matrices (ratios per doubling: x4.4, x6.3, x7.9, x9.9; x2218 from 25 to 400). Left-to-right took 0.31, 0.62, 0.43, 0.46 and 1.07 ms. At n = 400 the DP took 1.94 s and was 1817 times slower than left-to-right. Operation counts: DP splits tried 2,600 to 10,666,600; left-to-right 24 to 399 steps (x2.0 per doubling).
What I got wrong and why: The winner was right (left-to-right was faster at every size, even at n = 25) and the DP time at n = 400 (1.94 s) was inside my 0.5 to 3 s range, as was the gap (1817 times, I said at least 1,000). The DP ratio per doubling only reached about 8 for the large sizes (x7.9, x9.9); the first doubling (x4.4) was below my 8 +/- 40% range, because at small sizes a fixed cost of about 0.3 to 0.9 ms per run (probably call and timer overhead, I did not investigate) hides the real work. Left-to-right did not multiply by 2 per doubling in time: its times (0.31, 0.62, 0.43, 0.46, 1.07 ms) are noisy and nearly flat. Only its operation count doubled (24 to 399 steps), so my x2 prediction was only true for the count and not for the time.

## Entry G-2: G chain_length_small   (Laiba, 27/11/2026 3:17pm)
Experiment: chain DP vs plain recursion, 4, 6, 8, 10, 12 matrices
Expected winner: chain DP at every size, and the gap grows quickly.
Prediction: recursion makes 27, 243, 2187, 19683 and 177147 calls for 4, 6, 8, 10 and 12 matrices, so its time multiplies by about 9 for every +2 matrices (+/- 30%). The DP stays under 1 millisecond even at 12 matrices. At 12 matrices the recursion takes between 0.1 and 1 second and is at least 300 times slower than the DP.
Reasoning: plain recursion re-solves the same sub-chains again and again, so the number of calls grows like 3^n, and 3^2 = 9 per +2 matrices. The DP solves each sub-chain once and stores it, so it needs only about n^3 / 6 steps (286 for n = 12).
--- after the run ---
Result: The DP took 0.76, 0.76, 0.75, 0.91 and 0.79 ms for 4, 6, 8, 10 and 12 matrices (always under 1 ms). Recursion took 0.80, 0.95, 1.41, 7.97 and 70.0 ms. Recursion calls were 27, 243, 2187, 19683 and 177147 (exactly x9 per step), but the time ratios were x1.19, x1.48, x5.65 and x8.78. At 12 matrices recursion was 88 times slower than the DP.
What I got wrong and why: The call counts matched exactly (x9 per +2 matrices), the DP stayed under 1 ms and the DP was the winner. The time did not multiply by 9 for the first steps (x1.19 and x1.48) because the fixed cost of about 0.75 ms per run (the DP did only 16 steps at n = 4 and still took 0.76 ms) hides the small sizes; only the last step (x8.78) matched my prediction. At 12 matrices recursion took 70 ms, below my range of 0.1 to 1 s, and the gap was 88 times, not at least 300 times. I assumed about 1.5 microseconds per call, but the measured cost was about 0.4 microseconds per call (70 ms for 177,147 calls).

## Entry G-3: G drum_length   (Laiba, 27/11/2026 3:17pm)
Experiment: drum DP vs greedy by price per length, 5 drum lengths up to the longest drum in the data
Expected winner: greedy in time (it is much cheaper); the DP is the one that is guaranteed to find the best price, and this experiment measures time only.
Prediction: the drum DP time multiplies by 4 each time L doubles (+/- 40%). At the longest drum (about 2000 units) the DP takes between 0.3 and 2 seconds. The greedy grows more slowly, about 2 times per doubling (+/- 60%), and is at least 10 times faster than the DP at the longest drum.
Reasoning: the DP fills a table of L entries and tries every piece length up to L for each, so it is O(L^2) and 2^2 = 4 per doubling (about L^2 / 2 = 2 million steps at the longest drum). The greedy repeatedly scans the price list to pick the best price per length and cuts that piece, so its work is about (number of pieces) x (number of prices); the number of pieces grows roughly in proportion to L and the price list is fixed, so about 2 times per doubling.
--- after the run ---
Result: The drum DP took 1.36, 2.91, 10.5, 46.5 and 203 ms for L = 123, 247, 495, 991 and 1983 (ratios x2.1, x3.6, x4.4, x4.4). The greedy took 18.6, 35.3, 67.0, 146 and 351 ms (ratios x1.9, x1.9, x2.2, x2.4). The DP was faster at every size: the greedy was 13.6, 12.1, 6.4, 3.1 and 1.7 times slower. The greedy operation count was exactly L x 1983 at all five sizes (3,932,289 at L = 1983).
What I got wrong and why: The winner was wrong. I predicted the greedy would be at least 10 times faster at the longest drum, but the DP was 1.7 times faster (203 ms against 351 ms) and it was faster at every size. I assumed the greedy cuts a few large pieces and scans a small price list. The operation counts show that for every piece it scans the whole price list (1983 entries) and that it made about L cuts (L x 1983 steps), so its work is as large as the DP's L^2 / 2 steps and each step is heavier. The greedy growth (about x2 per doubling) matched my prediction. The DP growth matched for the last three doublings; the first (x2.1) was below my range because of the fixed cost per run. The DP at the longest drum (0.20 s) was faster than my 0.3 to 2 s range.

## Entry G-4: G drum_length_small   (Laiba, 27/11/2026 3:17pm)
Experiment: drum DP vs plain recursion, drum lengths 12, 14, 16, 18, 20
Expected winner: drum DP at every size.
Prediction: recursion makes 4096, 16384, 65536, 262144 and 1,048,576 calls for L = 12, 14, 16, 18, 20, so its time multiplies by about 4 for every +2 in L (+/- 30%). Every call scans the whole price list (about 2000 entries), so it is slow: about 0.1 to 0.5 seconds at L = 12 and between 30 and 150 seconds per run at L = 20. The drum DP stays under 0.2 milliseconds. If my laptop is slow, L = 20 could reach the 5-minute limit and be recorded as DNF.
Reasoning: recursion tries every first piece and re-solves the remaining drum from scratch, so the calls double with each extra unit of length (2^L), which is 2^2 = 4 per +2. The DP computes each length once, so it needs only about L^2 / 2 steps.
--- after the run ---
Result: Plain recursion took 0.067, 0.265, 1.08, 4.35 and 17.2 s for L = 12, 14, 16, 18 and 20 (ratios x3.95, x4.08, x4.02, x3.95). Calls were 4096, 16384, 65536, 262144 and 1,048,576. The DP took 0.74, 0.61, 0.50, 0.78 and 0.90 ms. No run was a DNF.
What I got wrong and why: The call counts and the x4 growth per +2 in L matched (3.95 to 4.08, inside +/- 30%), and the DP was the winner at every size. The absolute times were lower than I predicted: 0.067 s at L = 12 (I said 0.1 to 0.5 s) and 17.2 s at L = 20 (I said 30 to 150 s). The measured cost was about 16 microseconds per call, so my assumption that every call scans about 2000 prices at about 40 ns each was too pessimistic. I do not know exactly why. My prediction that the DP stays under 0.2 ms was wrong: it took 0.5 to 0.9 ms, the same fixed cost per run as in G-2.

## Entry H-1: H safety_switches   (Laiba, 27/11/2026 3:17pm)
Experiment: DPLL on 5 real cases of increasing number of switches (between about 7 and 50 switches)
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: DPLL stays fast: under 0.05 seconds even for the largest case (about 50 switches and 250 rules). From the smallest to the largest case the time grows by about 30 to 100 times (+/- 50%), and the number of search nodes stays close to the number of switches (very few backtracks).
Reasoning: the real cases are planted, so a satisfying assignment exists, and unit propagation and the pure-literal rule fix many switches without branching. Each search node simplifies a copy of the clause list, so the cost is about (nodes) x (rules); both grow with the case size, so the time grows roughly with the square of the size (the size ratio is about 7, so about 50 times).
--- after the run ---
Result: DPLL took 0.91, 1.04, 2.41, 1.26 and 2.54 ms for 7, 12, 24, 33 and 50 switches, with 6, 9, 44, 11 and 29 search nodes. The largest case took 2.5 ms and the time grew x2.8 from the smallest to the largest case.
What I got wrong and why: The under 0.05 s prediction was right (the largest case took 2.5 ms, 20 times less). The growth of 30 to 100 times was wrong (x2.8). The time was not smooth either: the 33-switch case (1.26 ms, 11 nodes) was faster than the 24-switch case (2.41 ms, 44 nodes). The number of nodes was not close to the number of switches in general (0.33 to 1.8 nodes per switch), and the 24-switch case needed 44 nodes, so it backtracked. I assumed the time grows with the square of the case size. In fact the fixed cost per run (about 0.8 ms) and how hard each case is (its number of search nodes) matter more than its size.

## Entry H-2: H safety_switches_small   (Laiba, 27/11/2026 3:17pm)
Experiment: DPLL vs brute force on small tier S cases (14 switches or fewer)
Expected winner: DPLL at every size.
Prediction: at the largest of these cases (14 switches) DPLL is at least 10 times faster than brute force. Brute force is irregular (+/- 100%), because it stops at the first satisfying assignment it finds, so its time depends on where the planted assignment happens to be; on average it doubles with every extra switch.
Reasoning: brute force tries up to 2^n assignments and checks every rule for each. DPLL uses unit propagation and branches only when it has to, so on 14 switches it explores a few dozen nodes at most.
--- after the run ---
Result: DPLL took 0.85, 0.61, 0.49, 0.65 and 0.67 ms and brute force took 1.09, 0.51, 0.42, 2.72 and 12.0 ms for 7, 9, 12, 13 and 14 switches. Brute force tried 51, 18, 1, 1074 and 1636 assignments. At 14 switches DPLL was 18 times faster.
What I got wrong and why: DPLL was at least 10 times faster at 14 switches (18 times), and brute force was irregular (1 to 1636 assignments, depending on where its first satisfying assignment is), as I predicted. DPLL was not the winner at every size: at 9 and 12 switches brute force was faster (0.51 against 0.61 ms and 0.42 against 0.49 ms). At 12 switches brute force found a solution at its first try (the first assignment it tries, all switches off, already satisfied every rule). Both algorithms took less than 1 ms on the small cases, so the fixed cost per run decides there. DPLL used 6 to 13 search nodes, as I expected.

## Entry H-3: H ration_items   (Laiba, 27/11/2026 3:17pm)
Experiment: subset-sum DP on 5 real cases of increasing number of items (up to about 100 items, targets up to about 18,500)
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: the time follows items x target, not the number of items alone. The largest case (about 1.8 million table cells) takes under 1 second (between 0.2 and 0.8 seconds). Growth between neighbouring cases is irregular (+/- 50%), because the targets differ from case to case.
Reasoning: the DP builds a table with one row per item and one column per possible sum up to the target, so it does items x (target + 1) steps. Real cases have both a different number of items and a different target, so the time is not a smooth function of the item count.
--- after the run ---
Result: The subset-sum DP filled 21,048; 76,680; 97,552; 305,316 and 1,420,900 table cells and took 1.28, 3.52, 4.65, 15.7 and 83.5 ms for 8, 15, 26, 36 and 100 items. That is about 46 to 61 ns per cell at every size.
What I got wrong and why: The time followed the number of cells (items x target) and not the items alone: about 46 to 61 ns per cell at all five sizes. Growth between neighbouring cases was irregular (the cell count grew x3.6, x1.3, x3.1 and x4.7), as I predicted. The largest case had 1.42 million cells (100 items and a target of 14,208), not 1.8 million, because I used the largest target (18,511) from a different case. It took 0.083 s, below my 0.2 to 0.8 s range: I assumed 110 to 440 ns per cell and the real cost was about 59 ns.

## Entry H-4: H tour_sites   (Laiba, 27/11/2026 3:17pm)
Experiment: Held-Karp vs nearest neighbour + 2-opt, 6, 8, 10, 12, 13 sites
Expected winner: nearest neighbour + 2-opt in time at every size. Held-Karp is the one that gives the exact shortest tour.
Prediction: Held-Karp steps are 160, 1344, 9216, 56320 and 135168, so its time multiplies by about 8.4, 6.9, 6.1 and 2.4 from step to step (+/- 40%); the last step is only +1 site, which is why it is smaller. At 13 sites Held-Karp takes between 0.1 and 0.5 seconds. The 2-opt heuristic stays under 2 milliseconds at all five sizes and grows only about 1.5 to 3 times per step.
Reasoning: Held-Karp is O(n^2 x 2^n): each extra site doubles the subsets and also adds more transitions. The heuristic only builds one tour and improves it with a few passes of O(n^2) swaps, so it is polynomial and tiny at these sizes.
--- after the run ---
Result: Held-Karp took 0.90, 1.41, 5.76, 31.6 and 72.5 ms for 6, 8, 10, 12 and 13 sites, with 160, 1344, 9216, 56320 and 135168 states (exactly as predicted). The time ratios were x1.57, x4.09, x5.48 and x2.30. Nearest neighbour + 2-opt took 0.66, 0.71, 1.01, 0.41 and 1.00 ms.
What I got wrong and why: The state counts were exactly right and 2-opt was faster at every size (72 times at 13 sites). The time ratios for the last two steps (x5.48 and x2.30) were inside my ranges, but the first two (x1.57 and x4.09) were below my predicted x8.4 and x6.9, because the fixed cost per run (about 0.7 ms) hides the small sizes. Held-Karp at 13 sites took 72.5 ms, below my 0.1 to 0.5 s range (about 0.5 microseconds per state, I had assumed more). The 2-opt time stayed under 2 ms as predicted, but it did not grow 1.5 to 3 times per step: it stayed flat and noisy (0.41 to 1.01 ms, and the 12-site run was faster than the 6-site run).

## Entry H-5: H cover_k_hard   (Laiba, 27/11/2026 3:17pm)
Experiment: vertex-cover branching on random cubic graphs (26 to 50 nodes) with k = (smallest cover) - 1, so no cover exists and the whole search tree is visited
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: the time multiplies by about 3 from one size to the next (between 2 and 4 times), because k grows by about 3 per step. The smallest case takes under 50 milliseconds and the largest between 0.5 and 10 seconds.
Reasoning: on a cubic graph the search either takes the highest-degree node (k - 1 left) or all 3 of its neighbours (k - 3 left), so the number of nodes follows T(k) = T(k-1) + T(k-3), which grows like 1.4656^k. 1.4656^3 is about 3.1 per +3 in k. Pruning and the degree bound should make it a little smaller.
--- after the run ---
Result: Branching took 2.8, 4.7, 12.0, 42.5 and 105 ms for k = 14, 17, 20, 24 and 27, with 192, 397, 1012, 3873 and 8373 search nodes. The time ratios were x1.67, x2.56, x3.55 and x2.48.
What I got wrong and why: Three of the four steps were inside my range of 2 to 4 times (x2.56, x3.55, x2.48); the first (x1.67) was lower because of the fixed cost per run. The smallest case took 2.8 ms (under my 50 ms limit). The number of nodes grew by about 1.34 per unit of k, less than the 1.4656 from T(k) = T(k-1) + T(k-3), so the pruning helped more than I expected. The largest case took 0.105 s, not 0.5 to 10 s: it had only 8,373 nodes and about 12.6 microseconds per node, while I had assumed about 30,000 nodes at about 50 microseconds each.

## Entry H-6: H cover_k   (Laiba, 27/11/2026 3:17pm)
Experiment: vertex-cover branching on 5 real cases with k up to 20
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: every real case takes under 5 milliseconds, and the time does not grow smoothly with k (irregular, +/- 100%). The number of search nodes stays a handful per case.
Reasoning: the real sensor graphs are planted, with a cover of size k that is easy to find, so the branching rule finds it after very few branches. The exponential worst case (see H-5) does not show up on these cases.
--- after the run ---
Result: Branching took 0.69, 0.87, 0.74, 0.92 and 0.95 ms for k = 2, 3, 7, 11 and 18, with 3, 4, 7, 9 and 17 search nodes.
What I got wrong and why: Every case took under 5 ms (all under 1 ms), as predicted, and the time was irregular (0.87 ms for k = 3 and 0.74 ms for k = 7), but it was almost flat between 0.69 and 0.95 ms, so it is dominated by the fixed cost per run and shows no real growth. The number of search nodes did not stay a handful: it grew roughly with k (3, 4, 7, 9 and 17 nodes), so 17 nodes at k = 18.

## Entry I-1: I n_sites   (Laiba, 27/11/2026 3:17pm)
Experiment: closest pair, divide and conquer vs brute force, 100, 200, 400, 800, 1600 sites
Expected winner: brute force or a tie at 100 sites; divide and conquer from 200 or 400 sites onward.
Prediction: brute force checks n(n-1)/2 pairs (4,950 to 1,279,200), so its time multiplies by 4 per doubling (+/- 30%), about 258 times from 100 to 1600. Divide and conquer multiplies by about 2.3 per doublg (+/- 40%), about 25 times overall. At 1600 sites divide and conquer is at least 10 times faster than brute force.
Reasoning: brute force is O(n^2). Divide and conquer is O(n log n), but it sorts the sites at each level with our own merge sort and checks a strip near the dividing line, which adds overhead in Python; that is why I expect the crossover to be at a few hundred sites and not at the smallest size.
--- after the run ---
Result: Divide and conquer took 1.46, 2.37, 4.26, 8.42 and 16.7 ms and brute force took 2.83, 11.0, 39.6, 164 and 647 ms for 100, 200, 400, 800 and 1600 sites. Brute force ratios were x3.9, x3.6, x4.15 and x3.9 (x229 overall); divide and conquer ratios were x1.6, x1.8, x2.0 and x2.0 (x11.5 overall). Divide and conquer was faster by 1.9, 4.7, 9.3, 19.5 and 38.7 times.
What I got wrong and why: Brute force grew x4 per doubling as predicted (x229 against my 258 times, inside the tolerance), divide and conquer was at least 10 times faster at 1600 sites (38.7 times), and each divide-and-conquer ratio was inside my 2.3 +/- 40% range. The crossover prediction was wrong: divide and conquer was already 1.9 times faster at 100 sites and there was no crossover. I expected the merge sorts and the strip checks to cost more in Python. At 100 sites divide and conquer needed 1,552 operations against 4,950 pair checks, and that was enough to win. The overall growth of divide and conquer (x11.5) was lower than my about 25 times.

## Entry I-2: I n_digits   (Laiba, 27/11/2026 3:17pm)
Experiment: Karatsuba vs schoolbook, 1000, 2000, 4000, 8000, 16000 digits
Expected winner: Karatsuba from 2000 digits onward; at 1000 digits I expect them to be within 30% of each other.
Prediction: schoolbook multiplies by 4 per doubling (+/- 30%) and Karatsuba by about 3 (+/- 40%). At 16000 digits Karatsuba is between 4 and 6 times faster than schoolbook (schoolbook about 2 to 5 seconds, Karatsuba about 0.4 to 1 second).
Reasoning: schoolbook multiplies every limb by every limb, O(n^2), and Karatsuba uses 3 half-size multiplications instead of 4, so O(n^1.585). The numbers are stored as base-10000 limbs (250 limbs at 1000 digits, 4000 at 16000), and Karatsuba falls back to schoolbook for pieces of 16 limbs or fewer. The recursion has list-copying overhead in Python, so the gain only becomes clear once the numbers are a few thousand digits long.
--- after the run ---
Result: Karatsuba took 5.85, 16.2, 54.0, 157 and 479 ms and schoolbook took 9.67, 40.6, 166, 676 and 2744 ms for 1000, 2000, 4000, 8000 and 16000 digits. Karatsuba ratios were x2.77, x3.33, x2.90 and x3.05; schoolbook ratios were x4.20, x4.09, x4.08 and x4.06. Karatsuba was faster by 1.65, 2.5, 3.1, 4.3 and 5.7 times. At 1000 digits the limb multiplications were 20,367 for Karatsuba and 62,500 for schoolbook.
What I got wrong and why: The growth rates (x3 and x4 per doubling) and the numbers at 16000 digits were inside my predictions (5.7 times faster, schoolbook 2.74 s, Karatsuba 0.48 s). I was wrong about 1000 digits: I said they would be within 30% of each other, but Karatsuba was already 1.65 times faster (5.85 ms against 9.67 ms). The operation counts explain it: at 250 limbs with a cutoff of 16 there are already several levels of recursion, and Karatsuba needed 3 times fewer limb multiplications. The list-copying overhead I expected to delay the gain was smaller than the saving.

## Entry Anamta-1: Module A, knapsack DP vs greedy by value/weight   (Anamta, 27 Nov 2026, 15:00)
Experiment: run_a.py. Pooled crates, n = 100, 200, 400, 800, 1600. Capacity = 0.35 x total weight of the first n crates (about 359 at n=100, about 5810 at n=1600). Primary = 0/1 knapsack DP, baseline = greedy by exact ratio.
Expected winner: Greedy on time, DP on value. Greedy sorts once, so it is O(n log n). The DP fills n x W cells and W grows with n, so it is about O(n^2) here.
Prediction: DP table cells: about 36k at n=100 and about 9.3M at n=1600 (+/- 10%). DP time at n=1600 is 4 s (+/- 60%). DP time at n=800 is 1 s (+/- 60%). Doubling n should multiply DP time by about 3.5 to 4.5, not by 2. Greedy time at n=1600 is 10 ms (+/- 100%), and greedy is at least 100 times faster than the DP at that size. Value ratio greedy/DP is between 0.97 and 1.00 at every size (+/- 0.02), and it is exactly 1.00 at some small sizes.
Reasoning: The cell count is n x W and W is proportional to n because capacity is a fixed fraction of the total weight. So the DP cost grows with the square of n. Greedy by ratio is usually close to optimal when there are many small crates, and a 0/1 capacity gap of one crate is small compared with the total value. I expect the log-log slope of DP time to be near 2.
--- after the run ---
Result: Median times (DP / greedy): n=100 6.7 ms / 1.4 ms; n=200 40.9 / 2.1 ms; n=400 105.3 / 4.7 ms; n=800 704.5 / 24.5 ms; n=1600 3.441 s / 29.1 ms. Table cells: 34,973 at n=100 and 9,280,998 at n=1600. Value ratio greedy/DP (computed by running both on the same instances, it is not stored in results.csv): 1.0000, 0.9989, 0.9995, 0.9998, 1.0000.
What I got wrong and why: Right: the cell counts (3% and 0.2% off), DP time at n=800 (0.70 s, predicted 1 s) and at n=1600 (3.44 s, predicted 4 s), and the value ratio (all between 0.998 and 1.000, exactly 1.0000 at n=100 and n=1600). Wrong: greedy at n=1600 took 29 ms, I predicted 10 ms +/- 100%, so I was about 3x too low. It does about 34k counted operations (15k comparisons, 17k moves) and I think the cost per operation of the merge sort with exact fraction compares in Python was larger than I assumed. The "at least 100x faster" claim held only at n=1600 (118x); at n=800 greedy was 29x faster. The growth per doubling of n was 6.1, 2.6, 6.7 and 4.9 times (log-log slope 2.25 from n=100 to n=1600), so the average is a little above my 3.5 to 4.5, and single steps jump around. I did not test why; the timer noise at small sizes (IQR up to 25% of the median at n=400) and the growing memory of the table (60 KB to 9.7 MB) are my guesses.

## Entry Anamta-2: Module B, Dijkstra + BFS vs Bellman-Ford vs BFS only   (Anamta, 27 Nov 2026, 15:10)
Experiment: run_b.py. Synthetic connected graphs (random spanning tree plus 20% extra roads, seed 14), V = 250, 500, 1000, 2000, 4000. Source 0, target V-1, no blocked roads. Algorithms: Dijkstra + BFS with own heap (primary), Bellman-Ford (baseline), BFS alone.
Expected winner: BFS alone is the fastest (it ignores weights). Between the two weighted algorithms I expect Bellman-Ford with early stop to be slightly faster or equal, not Dijkstra.
Prediction: BFS alone at V=4000 takes 5 ms (+/- 100%). Bellman-Ford at V=4000 takes 60 ms (+/- 100%). Dijkstra + BFS at V=4000 takes 70 ms (+/- 100%). The two weighted algorithms are within a factor of 2 of each other at every size, and Dijkstra does not win on time at V<=1000. Bellman-Ford needs between 10 and 40 passes on these graphs. Dijkstra's queue operations grow a little faster than linear (V log V) and the time doubles slightly more than 2x per step.
Reasoning: The graph is sparse (about 1.2 V edges) and random trees are shallow, so Bellman-Ford with early stop finishes in few passes. Dijkstra pays for Python heap operations with counters, and the primary also runs BFS. The plan notes that the quick runs already showed Bellman-Ford can match or beat Dijkstra here, so I am not predicting a Dijkstra win without a reason.
--- after the run ---
Result: Median times (Dijkstra+BFS / Bellman-Ford / BFS only) in ms: V=250 7.0 / 5.7 / 3.4; V=500 15.9 / 15.5 / 4.1; V=1000 35.4 / 26.7 / 9.0; V=2000 69.2 / 36.4 / 19.8; V=4000 130.0 / 203.3 / 58.6. Bellman-Ford edges examined 80,601 at V=4000 (9,596 arcs), so about 8.4 passes; at V=2000 about 6.3 passes. Dijkstra counted operations 196,452 vs Bellman-Ford 89,843 at V=4000.
What I got wrong and why: Right: BFS alone was the fastest at every size; the two weighted algorithms were within a factor of 2 at every size (Dijkstra/Bellman-Ford time 1.22, 1.02, 1.33, 1.90, 0.64); Dijkstra did not win at V<=1000; Dijkstra+BFS at V=4000 (130 ms) was inside my range of 70 ms +/- 100%. Wrong: (1) BFS alone took 58.6 ms, I predicted 5 ms; Bellman-Ford took 203 ms, I predicted 60 ms +/- 100% (3.4x too low). I forgot that every timed function builds the adjacency first (the bfs_only function in run_b.py does it inside the timed call), so the BFS number is mostly the cost of building the graph, not of the search. (2) Bellman-Ford needed about 6 to 8 passes, not 10 to 40; random sparse graphs are shallower than I thought. (3) I predicted Bellman-Ford would be faster or equal; that was true only up to V=2000. At V=4000 Dijkstra was 1.56x faster even though it counted more operations, so counted operations and time did not agree. Bellman-Ford's IQR is large at V=2000 (23 ms, 64% of its median) and V=4000 (42 ms), so the crossover is uncertain. (4) Dijkstra time grew 2.3, 2.2, 1.9, 1.9 times per doubling, not "slightly more than 2" at the large sizes.

## Entry Anamta-3: Module C, greedy + weighted DP vs greedy by value, and brute force   (Anamta, 27 Nov 2026, 15:20)
Experiment: run_c.py. Pooled windows, n = 100, 200, 400, 800, 1600 (primary vs greedy by value). Second run: n = 8, 10, 12, 14, 16 (primary vs brute force).
Expected winner: Greedy by value is the fastest on time. The weighted DP is the best on value. Brute force loses clearly from n=12 on.
Prediction: Weighted DP at n=1600 takes 25 ms (+/- 100%) and greedy by value takes 12 ms (+/- 100%). Both grow slightly faster than linear (n log n: sort plus binary search), so the log-log slope is between 1.0 and 1.3. Value of greedy by value divided by value of the DP is 0.85 (between 0.7 and 0.95) at n=1600, and it is never above 1.0. Brute force at n=8 takes less than 1 ms and at n=16 takes 100 ms (+/- 200%). Each step of +2 in n multiplies brute force time by about 3 to 4 (it is exponential, 2^n at worst).
Reasoning: Sorting by finish time costs n log n and each window needs one binary search for the last compatible window, so the DP has no table over time. Greedy by value takes high-value windows first and blocks many small ones, so it loses value. Brute force tries subsets, so it doubles per extra window (pruning of overlaps lowers the base a little).
--- after the run ---
Result: Median times (weighted DP / greedy by value) in ms: n=100 2.0 / 1.5; n=200 4.7 / 3.5; n=400 11.1 / 7.5; n=800 27.4 / 12.0; n=1600 51.2 / 41.6. Value of greedy by value divided by value of DP (computed separately): 0.998, 0.896, 0.824, 0.747, 0.707. Brute force vs DP in ms: n=8 0.75 / 0.69; n=10 1.21 / 0.57; n=12 2.84 / 0.96; n=14 4.79 / 0.84; n=16 8.42 / 0.86. Subsets evaluated by brute force: 200, 445, 865, 1877, 3203.
What I got wrong and why: Right: greedy by value was the faster one at all five sizes; both log-log slopes were in my range (1.17 for the DP, 1.20 for greedy by value); value ratio at n=1600 was 0.707, at the lower edge of my 0.7 to 0.95 range, and never above 1.0; brute force at n=8 took under 1 ms; brute force at n=16 (8.4 ms) was inside 100 ms +/- 200%. Wrong: DP at n=1600 took 51 ms (predicted 25 ms +/- 100%, just outside) and greedy by value 41.6 ms (predicted 12 ms, 3.5x too low). Greedy by value checks conflicts against already chosen windows (32,900 items examined at n=1600 vs 16,414 for the DP), so it is not as cheap as the sort suggested and its advantage over the DP is only 1.2x at n=1600. Brute force grew 1.6, 2.3, 1.7, 1.8 times per +2 windows, not 3 to 4. Its subsets grew only 16 times from n=8 to n=16 (about 1.4x per window instead of 2x) because overlapping windows are pruned; I said pruning lowers the base a little, but on these real windows it lowers it a lot. Also, at n<=16 the DP takes under 1 ms, which is near the timer noise, so I cannot say who wins before n=12.

## Entry Anamta-4: Campaign, seven days, primary vs baseline on five cases   (Anamta, 27 Nov 2026, 15:30)
Experiment: run_campaign.py. Cases ids[4] and ids[14] (tier S), ids[24] (tier M), ids[44] (tier L), ids[47] (trap 47). Each case is run as seven days with primary modules and with baseline modules. Median of 5 runs.
Expected winner: The primary campaign loads more total value over the week on every case. The baseline is faster on time.
Prediction: Primary total loaded value is greater than or equal to baseline on all five cases, and strictly greater on at least 3 of the 5. On trap 47 the loading day shows greedy 110 against DP 184, and days 3, 6 and 7 are skipped with NO_ROUTE. Invariant errors are 0 for both primary and baseline on all five cases. Time per campaign run: tier S 0.3 s (+/- 150%), tier L 2 s (+/- 150%). The primary is 2 to 10 times slower than the baseline because of the knapsack DP and the heap-based routing.
Reasoning: Greedy by ratio is often optimal or close to it, so on some cases the two will tie. Trap 47 is built so that greedy picks the best-looking crate and loses. Time is dominated by the knapsack table on loading days, which scales with crates times capacity, and larger tiers have more crates and a larger truck.
--- after the run ---
Result: Total value loaded over the week (primary / baseline): 14-04 (S) 2413 / 2409; 14-14 (S) 2815 / 2700; 14-24 (M) 33929 / 33904; 14-44 (L) 241841 / 241823; 14-47 (trap) 736 / 458. Invariant errors: 0 in all ten runs. Median time (primary / baseline): 7.6 / 6.8 ms; 11.5 / 10.4 ms; 0.320 / 0.239 s; 5.30 / 5.96 s; 3.29 / 5.04 s. On trap 47 the DP loaded 184 on days 1, 2, 4 and 5 and greedy loaded 110, 128, 110 and 110; days 3, 6 and 7 were NO_ROUTE for both.
What I got wrong and why: Right: primary >= baseline on all five cases (strictly greater on all five, I predicted at least 3); 0 invariant errors; the trap 47 loading days (184 vs 110) and the NO_ROUTE days 3, 6, 7. Wrong: (1) The gain is tiny except on the trap: +4, +115, +25, +18 units on the first four cases (0.007% on the L case) and +278 (+61%) on trap 47. I expected a gap on "some" cases but did not expect it to be this small, the knapsack greedy is nearly optimal on these data (same as module A). (2) Times: tier S took 8 to 12 ms, I predicted 0.3 s (about 30x too high); tier L took 5.3 s, I predicted 2 s +/- 150% (just above the 5 s limit). (3) I predicted the primary would be 2 to 10 times slower than the baseline. It was 1.1 to 1.3 times slower on S and M, and not slower on L (5.30 +/- 0.35 s vs 5.96 +/- 0.53 s, overlapping IQRs) and trap 47 (3.29 s with IQR 2.24 s vs 5.04 s, so that comparison is also noisy). I did not profile the campaign, but my guess is that the time is dominated by work that both versions share and not by the knapsack table, so the module-A cost did not show up.

## Entry D-1: D n_alarms   (Imtishal, 27/11/2026 4:55pm)
Experiment: binary heap vs linear scan, one alarm released per tick, 250, 500, 1000, 2000 and 4000 alarms taken in alarm_id order from the pooled cases. Same alarms for both algorithms.
Expected winner: linear scan or a tie at 250 and 500 alarms; heap from 1000 alarms onward.
Prediction: the heap makes exactly 2n queue operations (n pushes and n pops), so 500 to 8000. The scan makes about n^2 / 6 comparisons: about 2.7 million at 4000 alarms (between 1.3 and 3.6 million). The scan time multiplies by 4 per doubling (+/- 25%) and the heap time by about 2.2 (+/- 30%). At 4000 alarms the scan takes about 0.5 seconds (0.25 to 1.2) and the heap about 0.09 seconds (0.05 to 0.2), so the heap is about 5 times faster (between 2 and 15). At 250 alarms the heap is not faster than the scan (ratio between 0.5 and 2 either way).
Reasoning: alarms arrive about 1.5 per tick (1.2 to 1.8 in the case study) and only one leaves per tick. With arrival rate r the backlog grows to n(1 - 1/r) and then drains, and the scan touches the whole backlog at every tick, which adds up to 0.5 n^2 (1 - 1/r) = n^2 / 6 for r = 1.5. The heap does one push and one pop per alarm, each about log2(backlog) levels, so n log n. The heap run also pays for sorting the arrivals with our own merge sort and for tuple keys, which is why I do not expect it to win at the smallest sizes. I guessed 0.2 microseconds per scan comparison and about 10 microseconds per push plus pop.
--- after the run ---
Result:
What I got wrong and why:

## Entry E-1: E text_length   (Imtishal, 27/11/2026 4:55pm)
Experiment: KMP vs naive search on ordinary log text, first 5000, 10000, 20000, 40000 and 80000 symbols of the pooled log, all the patterns of the case (I assume about 6).
Expected winner: a tie. KMP has no gain on ordinary logs.
Prediction: the number of character comparisons is about 1.05 x n x (number of patterns) for naive and between 1.0 and 1.1 x n x (number of patterns) for KMP, so at 80000 symbols and 6 patterns both are about 0.5 million (naive / KMP between 0.9 and 1.1). Time doubles with the length for both (x2, +/- 20%). The ratio naive time / KMP time is between 0.7 and 1.4 at every size. At 80000 symbols both take about 0.17 seconds (0.08 to 0.35).
Reasoning: on text where the symbols are mixed, naive almost always fails at the first symbol of the pattern, so it costs about one comparison per position (the project data gives 1.05). KMP also does one comparison per text symbol when k is 0. The two loops have about the same Python overhead per step, so I do not expect a winner. The 6 patterns come from 4.0 million / (13.1 x 51,372) = 5.9 on trap 49, which is an estimate and not a count for the ordinary cases.
--- after the run ---
Result:
What I got wrong and why:

## Entry E-2: E trap_log   (Imtishal, 27/11/2026 4:55pm)
Experiment: KMP vs naive search on the whole log of trap case 14-49 (51,372 symbols, 99.3% one repeated block of 8 symbols or fewer), with the real patterns of that case.
Expected winner: KMP.
Prediction: naive makes about 4.0 million character comparisons (between 3.8 and 4.2 million). KMP makes about 0.4 million (between 0.3 and 0.65 million). The ratio of comparisons is about 10 (between 6 and 13). In time the gap is smaller: naive about 1.0 second (0.5 to 2), KMP about 0.15 seconds (0.08 to 0.3), ratio about 7 (between 3 and 12).
Reasoning: inside a repeated block naive matches a long part of the pattern at almost every position before it fails (13.1 comparisons per symbol per pattern, from the case study), while KMP never goes back in the text, so it makes at most 2 comparisons per symbol per pattern. A KMP step costs more Python work than a naive comparison, so the time ratio should be lower than the ratio of comparisons.
--- after the run ---
Result:
What I got wrong and why:

## Entry E-3: E edit_length   (Imtishal, 27/11/2026 4:55pm)
Experiment: edit distance DP with traceback, two reports of equal length 100, 200, 400, 800 and 905 symbols (905 is the longest real report).
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: the counter table_cells is exactly n x m: 10,000, 40,000, 160,000, 640,000 and 819,025. Time multiplies by 4 per doubling (+/- 25%) and by about 1.3 for the last step (+/- 25%). At 905 symbols the DP takes about 0.35 seconds (0.2 to 0.7). Peak memory at 905 symbols is about 15 MB (8 to 30 MB) and it multiplies by about 4 per doubling (+/- 30%).
Reasoning: the DP fills n x m cells with a constant amount of work each, so it is quadratic, and the whole table is kept for the traceback, so memory is quadratic too. The table is a list of lists of Python numbers: 8 bytes per cell for the pointer, plus about 32 bytes for every value above 256 that is not shared. I guessed 0.4 microseconds per cell. The traceback is only n + m steps and is small next to the table.
--- after the run ---
Result:
What I got wrong and why:

## Entry E-4: E huffman_alphabet   (Imtishal, 27/11/2026 4:55pm)
Experiment: Huffman vs fixed-length code on the first 20,000 symbols of the pooled log, keeping only the k most frequent symbols, k = 4, 8, 16, 32 and 38.
Expected winner: Huffman or a tie. It cannot be longer than the fixed code, and it only gains when the frequencies are uneven.
Prediction: heap operations are exactly 4k - 2: 14, 30, 62, 126 and 150. The time does not depend on k: it changes by less than 20% between k = 4 and k = 38 and stays at a few milliseconds (1 to 6), because counting the symbols in 20,000 characters is most of the work. For k = 4, 8, 16 and 32 the Huffman length is between 96% and 100% of the fixed length. For k = 38 the fixed code needs 6 bits, because 38 is not a power of 2, and Huffman needs between 5.2 and 5.4 bits per symbol, so between 86% and 90% of the fixed length.
Reasoning: Huffman pushes k leaves and k - 1 merged nodes and pops 2(k - 1) nodes and then the root, so 2k - 1 pushes and 2k - 1 pops. The ordinary logs have 38 symbols and the most frequent one is only 3% to 12% of the log, so the frequencies are close to equal and the entropy is close to log2(k) (5.25 for 38). When k is a power of 2 the fixed code is already almost optimal, and the gain at k = 38 comes only from 38 being far from 64.
--- after the run ---
Result:
What I got wrong and why:

## Entry E-5: E huffman_skew   (Imtishal, 27/11/2026 4:55pm)
Experiment: Huffman vs fixed-length code on whole real logs: the 7 cases of study 6 (Outbreak Camp, most frequent symbol 31% to 61% of the log) and the 8 cases of study 3 (Coastal Cyclone, 38 symbols, most frequent symbol 3% to 5%). Only the code length is compared.
Expected winner: Huffman in both, by much more in study 6.
Prediction: in study 6 the Huffman length is between 58% and 85% of the fixed length (saving 15% to 42%), about 72% on average, and the saving grows with the share of the top symbol. In study 3 it is between 85% and 90% (saving 10% to 15%), about 87%.
Reasoning: the Huffman length is close to the entropy of the symbol frequencies (within 1 bit per symbol, usually within 0.05). For a top symbol of 45% and 30 other symbols the entropy is about 3.7 bits against a fixed 5 or 6 bits. For a top symbol of 61% it is about 2.9 bits and for 31% about 4.3 bits. Study 3 is close to uniform over 38 symbols, which is about 5.2 bits against 6.
--- after the run ---
Result:
What I got wrong and why:

## Entry F-1: F n_locations   (Imtishal, 27/11/2026 4:55pm)
Experiment: Kruskal (own merge sort and union-find) vs Prim (own heap), synthetic connected graphs (random spanning tree plus 20% extra roads, seed 14), V = 250, 500, 1000, 2000, 4000, no closed roads, HQ is location 0.
Expected winner: Prim in time, by a small margin. Both must give the same cable cost.
Prediction: the total cable is identical for the two algorithms at every size. Kruskal examines every road, so edges_examined equals E, which is about 1.2 V (about 4,795 at V = 4000, +/- 10). Prim examines between 1.0 and 1.9 times E (about 7,000 at V = 4000). At V = 4000 Kruskal takes about 0.10 seconds (0.05 to 0.25) and Prim about 0.06 seconds (0.03 to 0.15). Prim is faster by a factor between 1.2 and 2.5 from V = 1000 onward, and at V = 250 either can win (within a factor of 2). Both multiply by about 2.2 per doubling (+/- 30%).
Reasoning: the graph is sparse, so E log E (sorting) and E log V (heap) are almost the same, and the winner is decided by the constant factor. Kruskal sorts all E roads with our own merge sort on tuple keys, about E log2 E = 58,000 comparisons at V = 4000, and then does 2E union-find searches. Prim keeps only the frontier in its heap, which stays small, and pushes each road at most twice. If I am wrong it will most likely be because merge sort is cheaper than I think.
--- after the run ---
Result:
What I got wrong and why:

## Entry F-2: F edge_density   (Imtishal, 27/11/2026 4:55pm)
Experiment: Kruskal vs Prim on synthetic connected graphs with V = 1000 and more extra roads: extra ratio 0.2, 1, 3 and 9, so E is about 1,200, 2,000, 4,000 and 10,000 (E / V from 1.2 to 10). The real data has at most 3 V roads, so the last density is outside the data and I will label it that way.
Expected winner: Prim in time at every density, by a margin that stays about the same.
Prediction: Kruskal examines exactly E roads at each density. From E = 1,200 to E = 10,000 (8.3 times more roads) Kruskal time multiplies by 9 to 12 and Prim time by 7 to 11. The ratio Kruskal time / Prim time stays between 1.0 and 2.5 at all four densities, and Kruskal never wins by more than 10%. At E = 10,000 Kruskal takes about 0.2 seconds (0.1 to 0.5).
Reasoning: Kruskal sorts E roads, so its cost is E log E, which is 8.3 x 1.25 = 10.4 times more for 8.3 times the roads. Prim pushes each road at most twice and pays log of the heap size, which grows slowly with E. The proposal says Prim should win on very dense graphs, but that is for Prim with an array. Our Prim uses the heap, so I do not expect the density to change the winner.
--- after the run ---
Result:
What I got wrong and why:
