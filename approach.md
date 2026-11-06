## 1. From story to numbers

Study 1, Delta Flood. "Small villages joined by raised roads": average degree 2.25 to 2.89 (rule 2.2 to 3.2). "Roads go under water in waves": 3 to 5 waves. Penalty weights favour 2, 4 and 6, so 43% to 72% of locations have penalty 2 or more (rule 40%). "Food and water matter most": 60% to 93% food and water crates (rule 55%).

Study 2, Mountain Earthquake. "A few roads and almost no alternatives": average degree 2.00 to 2.58 (rule 2.0 to 2.6). "The injured need medicine and tools": 55% to 75% medicine and tool crates (rule 45%). "Bursts of urgent calls follow each aftershock": alarm bursts and a mean priority of 6.82 to 8.13 (rule 6.0).

Study 3, Coastal Cyclone. "A port city and fishing villages": 30% to 38% shelters (rule 25%). "Storm surge closes roads in waves": 3 to 5 waves. "Rescue windows are short and overlap": windows of 30 to 240 minutes that start early, overlapping at least 2.6 others on average (rule 2). "The radio is full of noise": random symbols, so all 38 are used (rule 30).

Study 4, Urban Flash Flood. "Many alternative routes": average degree 3.78 to 5.14 (rule 3.5). "Calls arrive faster than anyone can answer": 1.51 to 1.74 alarms per tick on tiers M and L (rule 1.5). "Rare equipment is available": 27% to 53% rare crates (rule 10%).

Study 5, Landslide Corridor. "A single mountain highway": one long path with short shortcuts, average degree 1.78 to 2.33 (rule 2.4), at most 4 roads per location, farthest location 8 to 981 roads away (rule V/4). "A collapse cuts off whole communities": the broken link is in wave 1, so a target is unreachable in all seven cases.

Study 6, Outbreak Camp. "Medicine and water count": 58% to 75% medicine and water crates (rule 55%). "Supplies spoil": 53% to 88% of crates expire by hour 300 (rule 50%). "Beacons repeat the same messages": 3 to 5 repeating beacons leaning on one symbol, which fills 31% to 61% of the log (rule 25%).


## 2. Planted objects and claims

Every planted object is built first and the data is built around it, so it is correct by construction and no search is needed to find it.

The planted tour starts as the nearest-neighbour tour from site 0 and is then improved with 2-opt. A 2-opt move is only made when it shortens the tour, so the result can never be longer than the nearest-neighbour tour. The generator asserts this against both tie-breaks. For the sensor network, the cover of k nodes is chosen before any edge exists. Cover nodes are joined in a tree, every other node hangs on one cover node, and every extra edge gets an end in the cover, so the graph is connected and the cover touches every edge.

For the safety rules we draw the planted assignment first and keep a random three-literal rule only if that assignment satisfies it. The rules-per-switch ratio follows a plan of 7 low, 12 middle and 7 high cases among the 26 M and L cases. The planted rations are a subset of a quarter to a half of the items, and `rations_target` is their sum.

In the radio log, patterns that occur are cut from the log itself. A pattern that must not occur is kept only if a scan finds no match, and every count comes from that same naive scan, overlaps included. The `edit_bound` is the true distance, computed with a DP, plus 0 to 3. The six claims are found by exhaustive search on tier S, which is possible because those cases are small.

The validator does not import the generator and never trusts a field. V6a and V6b re-test the cover, every safety rule, the ration sum, the tour and its length. V5a recounts each pattern and recomputes the edit distance. V5b recomputes all six claims with dynamic programmes and a different exhaustive search. Variety 3 recounts the ratio bands.


## 3. The traps

All four trap cases are complete, valid cases. Each is covered by validator check V8, which recomputes the property from cases.xlsx alone.

**Case 46, dock-order trap (study 5).** 2,539 crates whose value, expiry and serial are monotone in crate_id order (3 of the 5 fields). It is hostile to anything that assumes random order: a quicksort that takes the first element as pivot degrades to O(n^2) on sorted input, so the sort inside module A must not depend on order. V8 counts the monotone fields and needs at least three.

**Case 47, best-looking-crate trap (study 6).** 12 crates, capacity 32: one tiny crate with the best value per kg, and two crates that each fill half the truck. Greedy by value per kg reaches 110 of the best 184 (59.8%, the limit is 60%), so module A needs dynamic programming. V8 runs its own greedy and its own DP and compares them.

**Case 48, shortest-looks-cheapest trap (study 1).** 2,777 locations, longest distance 2,312 roads (limit 500). To one target, a 3-road shortcut of slow roads competes with a detour of about 20 one-minute roads: the fewest-roads route costs 10.12 times the cheapest (limit 1.5). BFS alone gives the wrong cost, so module B needs Dijkstra for cost and BFS only for the fewest-roads route and reachability. V8 recomputes both.

**Case 49, near-miss trap (study 2).** 51,372 symbols, 99.3% of them one repeated block (the single symbol A), and six patterns of the form A...A plus one last symbol. Their first (length - 1) symbols match at 75% to 99% of all start positions. A naive scan restarts after each long partial match, about n x m work, so module E needs KMP or a similar linear method. V8 checks the 90% repetition and at least four such patterns.


## 4. What will be hard

Study 1, Delta Flood. Route planning (B): with penalties of 2 or more at 43% to 72% of locations, the fewest-roads route is dearer than the cheapest in 6 of 8 cases. Cable network (F): the waves leave only 1% to 89% of locations reachable.

Study 2, Mountain Earthquake. Emergency queue (D): bursts of up to 28 alarms in one tick and a mean priority of 7.7 to 7.9 make many alarms tie. Route planning (B): average degree 2.00 to 2.58 means one closed road often leaves no route.

Study 3, Coastal Cyclone. Rescue scheduling (C): each window overlaps at least 2.6 others on average, so choices conflict heavily. Radio logs (E): all 38 symbols occur and the top one is only 3% to 5%, so the compact code saves little.

Study 4, Urban Flash Flood. Emergency queue (D): 1.51 to 1.74 alarms per tick against one answer per tick leaves 98 to 1,921 alarms waiting. Route planning (B): degree 3.78 to 5.14 gives many near-equal routes.

Study 5, Landslide Corridor. Route planning (B): the farthest location is 8 to 981 roads away and one closed link cuts a target off. Cable network (F): only 0% to 58% of locations stay reachable, so the cable must skip cut-off locations.

Study 6, Outbreak Camp. Phrase search (E): one symbol fills 31% to 61% of the log and beacons repeat, so phrases match at many overlapping positions. Compact transmission (E): the skewed counts give a very uneven code.

Hard planning (H). Tier S (7 to 15 switches, 5 to 9 sites, 6 to 14 sensor nodes) allows exhaustive search. Tier L has 200 to 464 sites and 122 to 379 sensor nodes, so it does not; only rations (at most 100 items, target at most 18,511) still fit a table. On M and L, 7 of 26 cases have 4.1 to 4.45 rules per switch, near the ratio of about 4.3 where random 3-literal rules are hardest.
