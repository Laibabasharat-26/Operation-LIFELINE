## 3. The traps

All four trap cases are complete, valid cases. Each is covered by validator check V8, which recomputes the property from cases.xlsx alone.

**Case 46, dock-order trap (study 5).** 2,539 crates whose value, expiry and serial are monotone in crate_id order (3 of the 5 fields). It is hostile to anything that assumes random order: a quicksort that takes the first element as pivot degrades to O(n^2) on sorted input, so the sort inside module A must not depend on order. V8 counts the monotone fields and needs at least three.

**Case 47, best-looking-crate trap (study 6).** 12 crates, capacity 32: one tiny crate with the best value per kg, and two crates that each fill half the truck. Greedy by value per kg reaches 110 of the best 184 (59.8%, the limit is 60%), so module A needs dynamic programming. V8 runs its own greedy and its own DP and compares them.

**Case 48, shortest-looks-cheapest trap (study 1).** 2,777 locations, longest distance 2,312 roads (limit 500). To one target, a 3-road shortcut of slow roads competes with a detour of about 20 one-minute roads: the fewest-roads route costs 10.12 times the cheapest (limit 1.5). BFS alone gives the wrong cost, so module B needs Dijkstra for cost and BFS only for the fewest-roads route and reachability. V8 recomputes both.

**Case 49, near-miss trap (study 2).** 51,372 symbols, 99.3% of them one repeated block (the single symbol A), and six patterns of the form A...A plus one last symbol. Their first (length - 1) symbols match at 75% to 99% of all start positions. A naive scan restarts after each long partial match, about n x m work, so module E needs KMP or a similar linear method. V8 checks the 90% repetition and at least four such patterns.