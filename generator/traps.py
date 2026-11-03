from fractions import Fraction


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


if __name__ == "__main__":
    import random
    rows = {"crates": []}
    info = {}
    make_trap47("14-47", random.Random("test"), rows, info)
    g, b = info["trap47"]
    print("crates:", len(rows["crates"]), "capacity:", info["capacity"])
    print("greedy:", g, "best:", b, "ratio:", round(g / b, 3))