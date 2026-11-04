"""Chains module (sheets: pipeline_dims, drum_prices).

pipeline_dims: n + 1 integers from 2 to 100 for a chain of n stages (matrix i is
dim(i - 1) by dim(i)).
drum_prices: price of a piece of length j for j = 1..L, a positive integer up to 500.
The prices are deliberately NOT proportional to length (concave overall, with noise
and a few bonus lengths), so the best way to cut a drum is not obvious.
"""
import random

STAGES = {"S": (4, 8), "M": (15, 60), "L": (100, 300), "X": (100, 300)}
DRUM_LEN = {"S": (5, 14), "M": (40, 200), "L": (500, 2000), "X": (500, 2000)}


def not_proportional(prices):
    """True if price(j) / j is not the same for every j (whole-number test)."""
    return any(prices[j - 1] * 1 != prices[0] * j for j in range(2, len(prices) + 1))


def make_pipeline(cid, tier, rows, info):
    rng = random.Random(f"{cid}-pipeline")
    n = rng.randint(*STAGES[tier])
    dims = [rng.randint(2, 100) for _ in range(n + 1)]     # idx 0..n
    for idx, d in enumerate(dims):
        rows["pipeline_dims"].append([cid, idx, d])
    info["pipeline_dims"] = dims


def make_drum(cid, tier, rows, info):
    rng = random.Random(f"{cid}-drum")
    L = rng.randint(*DRUM_LEN[tier])
    while True:
        top = rng.randint(50, 500)                         # rough price of the whole drum
        e = rng.uniform(0.6, 0.95)                         # < 1: long pieces pay less per metre
        a = top / (L ** e)
        bonus = set(rng.sample(range(1, L + 1), max(1, L // 6)))   # a few sweet-spot lengths
        prices = []
        for j in range(1, L + 1):
            p = a * (j ** e) * rng.uniform(0.85, 1.15)
            if j in bonus:
                p *= 1.25
            prices.append(max(1, min(500, round(p))))
        if not_proportional(prices):
            break
    for j, p in enumerate(prices, start=1):
        rows["drum_prices"].append([cid, j, p])
    info["drum_len"] = L
    info["drum_prices"] = prices                           # prices[j - 1] is the price of length j
