"""Claims module (sheet: claims) - tier S only.

Every optimum is found by exhaustive search that we wrote ourselves: it looks at
every feasible choice, with no dynamic programming and no pruning by bounds.
Sizes on tier S keep this fast (at most 20 crates, 20 windows, 9 sites, drum 14).
The numbers are cross-checked against independent methods in test_claims.py.
"""
from sensors import min_vertex_cover


def best_cargo(weights, values, capacity):
    """Best total value of crates within capacity: try every subset that fits."""
    n = len(weights)

    def go(i, left, total):
        if i == n:
            return total
        best = go(i + 1, left, total)                        # leave crate i
        if weights[i] <= left:                               # take crate i
            best = max(best, go(i + 1, left - weights[i], total + values[i]))
        return best

    return go(0, capacity, 0)


def compatible(a, b):
    """Windows are (start, finish, value); touching windows are compatible."""
    return a[1] <= b[0] or b[1] <= a[0]


def best_windows(wins):
    """(most windows, most total value) over every set of pairwise compatible windows."""
    n = len(wins)
    best = [0, 0]

    def go(i, chosen, value):
        if len(chosen) > best[0]:
            best[0] = len(chosen)
        if value > best[1]:
            best[1] = value
        for j in range(i, n):
            if all(compatible(wins[j], wins[c]) for c in chosen):
                chosen.append(j)
                go(j + 1, chosen, value + wins[j][2])
                chosen.pop()

    go(0, [], 0)
    return best[0], best[1]


def best_drum(prices, length):
    """Best total price: the first piece can be any length j, then cut the rest the same way."""
    if length == 0:
        return 0
    return max(prices[j - 1] + best_drum(prices, length - j) for j in range(1, length + 1))


def shortest_tour(pts):
    """Shortest closed Manhattan tour from site 0: try every order of the other sites."""
    n = len(pts)

    def d(a, b):
        return abs(pts[a][0] - pts[b][0]) + abs(pts[a][1] - pts[b][1])

    used = [False] * n
    used[0] = True
    best = [None]

    def go(cur, count, length):
        if count == n:
            total = length + d(cur, 0)                       # come back to site 0
            if best[0] is None or total < best[0]:
                best[0] = total
            return
        for j in range(1, n):
            if not used[j]:
                used[j] = True
                go(j, count + 1, length + d(cur, j))
                used[j] = False

    go(0, 1, 0)
    return best[0]


def make_claims(cid, rows, info):
    crates = [r for r in rows["crates"] if r[0] == cid]
    weights = [r[3] for r in crates]
    values = [r[4] for r in crates]
    cargo = best_cargo(weights, values, info["capacity"])
    w_count, w_value = best_windows(info["windows"])
    drum = best_drum(info["drum_prices"], info["drum_len"])
    tour = shortest_tour(info["sites"])
    cover = min_vertex_cover(info["sensor_nodes"], info["sensor_edge_list"])

    assert tour <= info["tour_length"], "planted tour is shorter than the proven optimum"
    assert cover <= info["sensor_k"], "planted cover is smaller than the proven minimum"
    rows["claims"].append([cid, cargo, w_count, w_value, drum, tour, cover])
    info["claims"] = (cargo, w_count, w_value, drum, tour, cover)
