"""Rations module (sheet: rations, rations_target in cases). 

A planted subset is chosen first; rations_target is its sum, so an exact
solution exists by construction.
"""
import random

RATION_COUNT = {"S": (8, 20), "M": (24, 40), "L": (50, 100), "X": (50, 100)}


def make_rations(cid, tier, rows, info):
    rng = random.Random(f"{cid}-rations")
    n = rng.randint(*RATION_COUNT[tier])
    values = [rng.randint(1, 1000) for _ in range(n)]
    size = rng.randint(max(1, n // 4), max(2, n // 2))     # never the whole set
    planted = set(rng.sample(range(n), size))
    target = sum(values[i] for i in planted)
    for item in range(n):
        rows["rations"].append([cid, item, values[item], 1 if item in planted else 0])
    info["rations_target"] = target
