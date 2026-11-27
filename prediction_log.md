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
Result:
What I got wrong and why:

## Entry G-2: G chain_length_small   (Laiba, 27/11/2026 3:17pm)
Experiment: chain DP vs plain recursion, 4, 6, 8, 10, 12 matrices
Expected winner: chain DP at every size, and the gap grows quickly.
Prediction: recursion makes 27, 243, 2187, 19683 and 177147 calls for 4, 6, 8, 10 and 12 matrices, so its time multiplies by about 9 for every +2 matrices (+/- 30%). The DP stays under 1 millisecond even at 12 matrices. At 12 matrices the recursion takes between 0.1 and 1 second and is at least 300 times slower than the DP.
Reasoning: plain recursion re-solves the same sub-chains again and again, so the number of calls grows like 3^n, and 3^2 = 9 per +2 matrices. The DP solves each sub-chain once and stores it, so it needs only about n^3 / 6 steps (286 for n = 12).
--- after the run ---
Result:
What I got wrong and why:

## Entry G-3: G drum_length   (Laiba, 27/11/2026 3:17pm)
Experiment: drum DP vs greedy by price per length, 5 drum lengths up to the longest drum in the data
Expected winner: greedy in time (it is much cheaper); the DP is the one that is guaranteed to find the best price, and this experiment measures time only.
Prediction: the drum DP time multiplies by 4 each time L doubles (+/- 40%). At the longest drum (about 2000 units) the DP takes between 0.3 and 2 seconds. The greedy grows more slowly, about 2 times per doubling (+/- 60%), and is at least 10 times faster than the DP at the longest drum.
Reasoning: the DP fills a table of L entries and tries every piece length up to L for each, so it is O(L^2) and 2^2 = 4 per doubling (about L^2 / 2 = 2 million steps at the longest drum). The greedy repeatedly scans the price list to pick the best price per length and cuts that piece, so its work is about (number of pieces) x (number of prices); the number of pieces grows roughly in proportion to L and the price list is fixed, so about 2 times per doubling.
--- after the run ---
Result:
What I got wrong and why:

## Entry G-4: G drum_length_small   (Laiba, 27/11/2026 3:17pm)
Experiment: drum DP vs plain recursion, drum lengths 12, 14, 16, 18, 20
Expected winner: drum DP at every size.
Prediction: recursion makes 4096, 16384, 65536, 262144 and 1,048,576 calls for L = 12, 14, 16, 18, 20, so its time multiplies by about 4 for every +2 in L (+/- 30%). Every call scans the whole price list (about 2000 entries), so it is slow: about 0.1 to 0.5 seconds at L = 12 and between 30 and 150 seconds per run at L = 20. The drum DP stays under 0.2 milliseconds. If my laptop is slow, L = 20 could reach the 5-minute limit and be recorded as DNF.
Reasoning: recursion tries every first piece and re-solves the remaining drum from scratch, so the calls double with each extra unit of length (2^L), which is 2^2 = 4 per +2. The DP computes each length once, so it needs only about L^2 / 2 steps.
--- after the run ---
Result:
What I got wrong and why:

## Entry H-1: H safety_switches   (Laiba, 27/11/2026 3:17pm)
Experiment: DPLL on 5 real cases of increasing number of switches (between about 7 and 50 switches)
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: DPLL stays fast: under 0.05 seconds even for the largest case (about 50 switches and 250 rules). From the smallest to the largest case the time grows by about 30 to 100 times (+/- 50%), and the number of search nodes stays close to the number of switches (very few backtracks).
Reasoning: the real cases are planted, so a satisfying assignment exists, and unit propagation and the pure-literal rule fix many switches without branching. Each search node simplifies a copy of the clause list, so the cost is about (nodes) x (rules); both grow with the case size, so the time grows roughly with the square of the size (the size ratio is about 7, so about 50 times).
--- after the run ---
Result:
What I got wrong and why:

## Entry H-2: H safety_switches_small   (Laiba, 27/11/2026 3:17pm)
Experiment: DPLL vs brute force on small tier S cases (14 switches or fewer)
Expected winner: DPLL at every size.
Prediction: at the largest of these cases (14 switches) DPLL is at least 10 times faster than brute force. Brute force is irregular (+/- 100%), because it stops at the first satisfying assignment it finds, so its time depends on where the planted assignment happens to be; on average it doubles with every extra switch.
Reasoning: brute force tries up to 2^n assignments and checks every rule for each. DPLL uses unit propagation and branches only when it has to, so on 14 switches it explores a few dozen nodes at most.
--- after the run ---
Result:
What I got wrong and why:

## Entry H-3: H ration_items   (Laiba, 27/11/2026 3:17pm)
Experiment: subset-sum DP on 5 real cases of increasing number of items (up to about 100 items, targets up to about 18,500)
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: the time follows items x target, not the number of items alone. The largest case (about 1.8 million table cells) takes under 1 second (between 0.2 and 0.8 seconds). Growth between neighbouring cases is irregular (+/- 50%), because the targets differ from case to case.
Reasoning: the DP builds a table with one row per item and one column per possible sum up to the target, so it does items x (target + 1) steps. Real cases have both a different number of items and a different target, so the time is not a smooth function of the item count.
--- after the run ---
Result:
What I got wrong and why:

## Entry H-4: H tour_sites   (Laiba, 27/11/2026 3:17pm)
Experiment: Held-Karp vs nearest neighbour + 2-opt, 6, 8, 10, 12, 13 sites
Expected winner: nearest neighbour + 2-opt in time at every size. Held-Karp is the one that gives the exact shortest tour.
Prediction: Held-Karp steps are 160, 1344, 9216, 56320 and 135168, so its time multiplies by about 8.4, 6.9, 6.1 and 2.4 from step to step (+/- 40%); the last step is only +1 site, which is why it is smaller. At 13 sites Held-Karp takes between 0.1 and 0.5 seconds. The 2-opt heuristic stays under 2 milliseconds at all five sizes and grows only about 1.5 to 3 times per step.
Reasoning: Held-Karp is O(n^2 x 2^n): each extra site doubles the subsets and also adds more transitions. The heuristic only builds one tour and improves it with a few passes of O(n^2) swaps, so it is polynomial and tiny at these sizes.
--- after the run ---
Result:
What I got wrong and why:

## Entry H-5: H cover_k_hard   (Laiba, 27/11/2026 3:17pm)
Experiment: vertex-cover branching on random cubic graphs (26 to 50 nodes) with k = (smallest cover) - 1, so no cover exists and the whole search tree is visited
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: the time multiplies by about 3 from one size to the next (between 2 and 4 times), because k grows by about 3 per step. The smallest case takes under 50 milliseconds and the largest between 0.5 and 10 seconds.
Reasoning: on a cubic graph the search either takes the highest-degree node (k - 1 left) or all 3 of its neighbours (k - 3 left), so the number of nodes follows T(k) = T(k-1) + T(k-3), which grows like 1.4656^k. 1.4656^3 is about 3.1 per +3 in k. Pruning and the degree bound should make it a little smaller.
--- after the run ---
Result:
What I got wrong and why:

## Entry H-6: H cover_k   (Laiba, 27/11/2026 3:17pm)
Experiment: vertex-cover branching on 5 real cases with k up to 20
Expected winner: no competitor in this experiment, so I predict its growth only.
Prediction: every real case takes under 5 milliseconds, and the time does not grow smoothly with k (irregular, +/- 100%). The number of search nodes stays a handful per case.
Reasoning: the real sensor graphs are planted, with a cover of size k that is easy to find, so the branching rule finds it after very few branches. The exponential worst case (see H-5) does not show up on these cases.
--- after the run ---
Result:
What I got wrong and why:

## Entry I-1: I n_sites   (Laiba, 27/11/2026 3:17pm)
Experiment: closest pair, divide and conquer vs brute force, 100, 200, 400, 800, 1600 sites
Expected winner: brute force or a tie at 100 sites; divide and conquer from 200 or 400 sites onward.
Prediction: brute force checks n(n-1)/2 pairs (4,950 to 1,279,200), so its time multiplies by 4 per doubling (+/- 30%), about 258 times from 100 to 1600. Divide and conquer multiplies by about 2.3 per doublg (+/- 40%), about 25 times overall. At 1600 sites divide and conquer is at least 10 times faster than brute force.
Reasoning: brute force is O(n^2). Divide and conquer is O(n log n), but it sorts the sites at each level with our own merge sort and checks a strip near the dividing line, which adds overhead in Python; that is why I expect the crossover to be at a few hundred sites and not at the smallest size.
--- after the run ---
Result:
What I got wrong and why:

## Entry I-2: I n_digits   (Laiba, 27/11/2026 3:17pm)
Experiment: Karatsuba vs schoolbook, 1000, 2000, 4000, 8000, 16000 digits
Expected winner: Karatsuba from 2000 digits onward; at 1000 digits I expect them to be within 30% of each other.
Prediction: schoolbook multiplies by 4 per doubling (+/- 30%) and Karatsuba by about 3 (+/- 40%). At 16000 digits Karatsuba is between 4 and 6 times faster than schoolbook (schoolbook about 2 to 5 seconds, Karatsuba about 0.4 to 1 second).
Reasoning: schoolbook multiplies every limb by every limb, O(n^2), and Karatsuba uses 3 half-size multiplications instead of 4, so O(n^1.585). The numbers are stored as base-10000 limbs (250 limbs at 1000 digits, 4000 at 16000), and Karatsuba falls back to schoolbook for pieces of 16 limbs or fewer. The recursion has list-copying overhead in Python, so the gain only becomes clear once the numbers are a few thousand digits long.
--- after the run ---
Result:
What I got wrong and why: