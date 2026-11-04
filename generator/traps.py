from fractions import Fraction
import heapq
from collections import deque

def knapsack_best(weights, values, capacity):
    """Exact best total value within capacity (0/1 knapsack, my own DP)."""
    best = [0] * (capacity + 1)
    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):
            if best[c - w] + v > best[c]:
                best[c] = best[c - w] + v
    return best[capacity]


def greedy_value(weights, values, capacity):
    """Take crates by decreasing value per kg; skip the ones that do not fit."""
    order = sorted(range(len(weights)),
                   key=lambda i: Fraction(values[i], weights[i]), reverse=True)
    total, left = 0, capacity
    for i in order:
        if weights[i] <= left:
            left -= weights[i]
            total += values[i]
    return total


def greedy_fails(weights, values, capacity):
    return greedy_value(weights, values, capacity) < knapsack_best(weights, values, capacity)


def make_trap47(cid, rng, rows, info):
    """Case 47: greedy by value per kg reaches at most 60% of the best total value."""
    while True:
        m = rng.randint(16, 20)
        C = 2 * m
        v = rng.randint(90, 100)           # the two big crates
        u = rng.randint(10, 18)            # the tiny, tempting crate
        items = [(1, u), (m, v), (m, v)]
        for _ in range(rng.randint(9, 17)):          # fillers: low value per kg
            items.append((rng.randint(m, 20), rng.randint(10, 30)))
        rng.shuffle(items)

        weights = [w for w, _ in items]
        values = [x for _, x in items]
        total = sum(weights)
        if not (total <= 10 * C <= 7 * total):       # capacity must be 10% to 70% of total weight
            continue
        best = knapsack_best(weights, values, C)
        greedy = greedy_value(weights, values, C)
        if 10 * greedy <= 6 * best:                  # the trap rule, checked exactly
            break

    serials = rng.sample(range(10_000_000, 100_000_000), len(items))
    for i, (w, x) in enumerate(items):
        rows["crates"].append([cid, i + 1, rng.randrange(5), w, x,
                               rng.randint(0, 999), serials[i]])
    info["capacity"] = C
    info["trap47"] = (greedy, best)


def is_monotone(seq):
    up = all(a <= b for a, b in zip(seq, seq[1:]))
    down = all(a >= b for a, b in zip(seq, seq[1:]))
    return up or down


def make_trap46(cid, rng, rows, info):
    """Case 46: crate list already sorted in at least 3 of the 5 fields."""
    n = rng.randint(1500, 3000)
    values = sorted(rng.randint(10, 100) for _ in range(n))                   # non-decreasing
    expiries = sorted((rng.randint(0, 999) for _ in range(n)), reverse=True)  # non-increasing
    serials = sorted(rng.sample(range(10_000_000, 100_000_000), n))           # increasing
    weights = [rng.randint(1, 20) for _ in range(n)]                          # random

    per_kg = [values[i] / weights[i] for i in range(n)]
    fields = [values, weights, expiries, serials, per_kg]
    assert sum(is_monotone(f) for f in fields) >= 3, "trap 46 rule failed"

    for i in range(n):
        rows["crates"].append([cid, i + 1, rng.randrange(5), weights[i],
                               values[i], expiries[i], serials[i]])
    info["capacity"] = max(1, round(sum(weights) * rng.uniform(0.15, 0.65)))

# ---------- trap 48: shortest-looks-cheapest ----------
def route_costs(V, edges, minutes, penalties, source=0):
    """For every location: fewest roads, cheapest cost (Dijkstra), and the
    cheapest cost among the fewest-road routes. Step cost = minutes + penalty of the new location."""
    adj = [[] for _ in range(V)]
    for (u, v), m in zip(edges, minutes):
        adj[u].append((v, m + penalties[v]))
        adj[v].append((u, m + penalties[u]))

    INF = float("inf")
    cheap = [INF] * V
    cheap[source] = 0
    heap = [(0, source)]
    while heap:
        d, x = heapq.heappop(heap)
        if d > cheap[x]:
            continue
        for y, c in adj[x]:
            if d + c < cheap[y]:
                cheap[y] = d + c
                heapq.heappush(heap, (d + c, y))

    hops = [None] * V
    hops[source] = 0
    fewest = [INF] * V
    fewest[source] = 0
    queue = deque([source])
    while queue:                       # BFS: layer by layer, so fewest[x] is final when x is popped
        x = queue.popleft()
        for y, c in adj[x]:
            if hops[y] is None:
                hops[y] = hops[x] + 1
                queue.append(y)
            if hops[y] == hops[x] + 1 and fewest[x] + c < fewest[y]:
                fewest[y] = fewest[x] + c
    return hops, cheap, fewest


def make_trap48_roads(cid, rng, rows, info):
    """Case 48. Target T has two ways in from the HQ:
       a 3-road shortcut of slow roads, and a long detour of about 20 one-minute roads.
       A long dead-end tail from the HQ makes the longest distance at least 500 roads."""
    V = info["V"]
    penalties = info["penalties"]
    T = info["targets"][0]

    others = [i for i in range(1, V) if i != T]
    m = rng.randint(15, 25)
    by_penalty = sorted(others, key=lambda i: (penalties[i], rng.random()))
    chain = by_penalty[:m]                        # detour nodes: the cheapest locations
    chain_set = set(chain)
    rest = [i for i in others if i not in chain_set]
    rng.shuffle(rest)
    s1, s2 = rest[0], rest[1]
    tail = rest[2:]

    edge_min = {}

    def add(a, b, minutes):
        key = (min(a, b), max(a, b))
        if key in edge_min:
            return False
        edge_min[key] = minutes
        return True

    for a, b in [(0, s1), (s1, s2), (s2, T)]:     # few roads, but slow
        add(a, b, rng.randint(50, 60))
    detour = [0] + chain + [T]                    # many roads, but fast
    for a, b in zip(detour, detour[1:]):
        add(a, b, 1)
    line = [0] + tail                             # long dead-end tail
    for a, b in zip(line, line[1:]):
        add(a, b, rng.randint(1, 60))
    wanted = rng.randint(V // 10, V // 4)         # short chords inside the tail only
    made = tries = 0
    while made < wanted and tries < 20 * wanted:
        tries += 1
        i = rng.randrange(1, len(line) - 2)
        if add(line[i], line[i + 2], rng.randint(1, 60)):
            made += 1

    edges = sorted(edge_min)
    minutes = [edge_min[e] for e in edges]
    hops, cheap, fewest = route_costs(V, edges, minutes, penalties)
    assert None not in hops, "trap 48: network not connected"
    assert max(hops) >= 500, "trap 48: longest distance too short"
    assert 2 * fewest[T] >= 3 * cheap[T], "trap 48: fewest-roads route not costly enough"
    assert V - 1 <= len(edges) <= 3 * V

    items = list(zip(edges, minutes))
    rng.shuffle(items)
    for no, ((u, v), mins) in enumerate(items):
        rows["roads"].append([cid, no, u, v, mins, rng.randint(1, 100)])
    info["edges"] = [e for e, _ in items]
    info["cut_road"] = None
    info["trap48"] = (hops[T], fewest[T], cheap[T], max(hops))

if __name__ == "__main__":
    import random
    rows = {"crates": []}
    info = {}
    make_trap47("14-47", random.Random("test"), rows, info)
    g, b = info["trap47"]
    print("crates:", len(rows["crates"]), "capacity:", info["capacity"])
    print("greedy:", g, "best:", b, "ratio:", round(g / b, 3))