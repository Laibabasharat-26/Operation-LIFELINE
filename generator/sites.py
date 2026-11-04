"""Sites module (sheets: sites, tour; tour_length in cases).

Relief sites are distinct integer points in 0..999 x 0..999. The planted tour is
the nearest-neighbour tour from site 0 improved by our own 2-opt (site 0 stays
first). 2-opt only ever shortens a tour, so the planted tour can never be longer
than the nearest-neighbour tour. That is checked explicitly (tiers L and X).
"""
import random

SITE_COUNT = {"S": (5, 9), "M": (10, 16), "L": (200, 500), "X": (200, 500)}


def dist(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])           # Manhattan distance


def closed_length(pts, tour):
    n = len(tour)
    return sum(dist(pts[tour[i]], pts[tour[(i + 1) % n]]) for i in range(n))


def nearest_neighbour_tour(pts, prefer_low=True):
    """Always go to the nearest unvisited site from site 0. Ties: lowest (or highest) number."""
    n = len(pts)
    tour, seen = [0], [False] * n
    seen[0] = True
    cur = 0
    for _ in range(n - 1):
        best, best_d = None, None
        order = range(n) if prefer_low else range(n - 1, -1, -1)
        for j in order:
            if seen[j]:
                continue
            d = dist(pts[cur], pts[j])
            if best is None or d < best_d:
                best, best_d = j, d
        seen[best] = True
        tour.append(best)
        cur = best
    return tour


def two_opt(pts, tour):
    """Reverse a stretch of the tour whenever that shortens it; stop when nothing helps."""
    tour = tour[:]
    n = len(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):                        # position 0 (site 0) never moves
            for j in range(i + 1, n):
                a, b = pts[tour[i - 1]], pts[tour[i]]
                c, d = pts[tour[j]], pts[tour[(j + 1) % n]]
                if dist(a, c) + dist(b, d) < dist(a, b) + dist(c, d):
                    tour[i:j + 1] = reversed(tour[i:j + 1])
                    improved = True
    return tour


def make_sites(cid, tier, rows, info):
    rng = random.Random(f"{cid}-sites")
    n = rng.randint(*SITE_COUNT[tier])
    cells = rng.sample(range(1000 * 1000), n)             # distinct points
    pts = [(c // 1000, c % 1000) for c in cells]

    nn_low = closed_length(pts, nearest_neighbour_tour(pts, True))
    nn_high = closed_length(pts, nearest_neighbour_tour(pts, False))
    tour = two_opt(pts, nearest_neighbour_tour(pts, True))
    length = closed_length(pts, tour)

    assert sorted(tour) == list(range(n)) and tour[0] == 0
    assert length <= min(nn_low, nn_high), "planted tour longer than nearest-neighbour tour"

    for i, (x, y) in enumerate(pts):
        rows["sites"].append([cid, i, x, y])
    for step, site in enumerate(tour):
        rows["tour"].append([cid, step, site])
    info["sites"] = pts
    info["tour_length"] = length
    info["tour_nn"] = min(nn_low, nn_high)                # for our own checks only
