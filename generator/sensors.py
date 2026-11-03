"""Sensor network module (sheets: sensor_edges, sensor_cover).

A planted cover of k nodes is chosen first and every edge is built with at least
one end in it, so the cover is correct by construction. The graph is connected
and has at least n - 1 edges.
"""
import random
from itertools import combinations

SENSOR_NODES = {"S": (6, 14), "M": (20, 40), "L": (100, 400), "X": (100, 400)}


def make_sensors(cid, tier, rows, info):
    rng = random.Random(f"{cid}-sensors")
    n = rng.randint(*SENSOR_NODES[tier])
    k = rng.randint(max(2, n // 4), n // 2)               # 2 <= k <= n / 2
    cover = sorted(rng.sample(range(n), k))
    in_cover = set(cover)
    others = [x for x in range(n) if x not in in_cover]

    edges = set()

    def add(a, b):
        edges.add((min(a, b), max(a, b)))

    order = cover[:]
    rng.shuffle(order)
    for i in range(1, k):                                  # cover nodes joined in a tree
        add(order[i], order[rng.randrange(i)])
    for x in others:                                       # every other node hangs on a cover node
        add(x, rng.choice(cover))
    # now n - 1 edges and connected; add extra edges, each with an end in the cover
    max_edges = k * (n - k) + k * (k - 1) // 2
    target = min(len(edges) + rng.randint(0, 2 * n), max_edges)
    while len(edges) < target:
        c, y = rng.choice(cover), rng.randrange(n)
        if c != y:
            add(c, y)

    assert 2 <= k <= n / 2 and len(edges) >= n - 1
    assert all(u in in_cover or v in in_cover for u, v in edges)

    for u, v in sorted(edges):
        rows["sensor_edges"].append([cid, u, v])
    for node in cover:
        rows["sensor_cover"].append([cid, node])
    info["sensor_nodes"] = n
    info["sensor_k"] = k
    info["sensor_edge_list"] = sorted(edges)               # for the claims module


def min_vertex_cover(n, edges):
    """Brute force: fewest nodes touching every edge (use on tier S only; n <= 14)."""
    for size in range(n + 1):
        for subset in combinations(range(n), size):
            chosen = set(subset)
            if all(u in chosen or v in chosen for u, v in edges):
                return size
    return n
