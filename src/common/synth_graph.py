"""Synthetic connected graph: random spanning tree plus extra roads (statement 4.3)."""
import random

PENALTIES = [0, 1, 2, 4, 6]


def make_graph(V, seed=14, extra_ratio=0.2):
    """Returns (locations, roads) in the same format as the loader.
    minutes 1..60, penalties from {0,1,2,4,6}, cable 1..100, location 0 is the HQ."""
    rng = random.Random(seed)
    locations = [{"loc_id": i, "type": "D" if i == 0 else "J", "penalty": rng.choice(PENALTIES)}
                 for i in range(V)]
    locations[0]["penalty"] = 0
    roads = []
    seen = set()

    def add(u, v):
        key = (min(u, v), max(u, v))
        if u == v or key in seen:
            return
        seen.add(key)
        roads.append({"road_no": len(roads), "u": u, "v": v,
                      "minutes": rng.randint(1, 60), "cable": rng.randint(1, 100)})

    order = list(range(V))
    rng.shuffle(order)
    for i in range(1, V):                       # random spanning tree
        add(order[i], order[rng.randrange(i)])
    for _ in range(int(extra_ratio * V)):       # extra roads
        add(rng.randrange(V), rng.randrange(V))
    return locations, roads
