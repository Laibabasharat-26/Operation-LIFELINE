"""Safety module (sheets: safety_rules, safety_planted). 

The planted assignment is drawn first. Every rule is a random 3-literal rule on
three different switches, kept only if the planted assignment satisfies it, so the
instance is satisfiable by construction.

Rules per switch: tier S anywhere in 2.0..6.0. Cases 20..45 (the 26 M and L cases)
follow a plan with 7 low (2.5 <= r < 3.5), 12 mid (3.5 <= r <= 4.8) and 7 high
(4.8 < r <= 6.0) cases, which meets the variety rule (>=5, >=8, >=5).
"""
import random

SAFETY_VARS = {"S": (6, 15), "M": (20, 50), "L": (20, 50), "X": (20, 50)}


def band_plan(seed):
    """Which ratio band each of cases 20..45 gets (fixed by the group seed)."""
    bands = ["low"] * 7 + ["mid"] * 12 + ["high"] * 7
    random.Random(f"{seed}-safety-bands").shuffle(bands)
    return {20 + i: b for i, b in enumerate(bands)}


def allowed_rule_counts(n, band):
    """Whole-number tests only (no float rounding at the band edges)."""
    ms = range(2 * n, 6 * n + 1)                           # ratio 2.0 .. 6.0
    if band == "low":
        return [m for m in ms if 2 * m >= 5 * n and 2 * m < 7 * n]       # 2.5 <= m/n < 3.5
    if band == "mid":
        return [m for m in ms if 10 * m >= 35 * n and 10 * m <= 48 * n]  # 3.5 <= m/n <= 4.8
    if band == "high":
        return [m for m in ms if 10 * m > 48 * n]                        # 4.8 < m/n <= 6.0
    return list(ms)


def make_safety(cid, k, tier, rows, info):
    rng = random.Random(f"{cid}-safety")
    seed = int(cid.split("-")[0])
    n = rng.randint(*SAFETY_VARS[tier])
    band = band_plan(seed).get(k)                          # None for tier S and the traps
    m = rng.choice(allowed_rule_counts(n, band))

    planted = [rng.randint(0, 1) for _ in range(n)]       # planted[j-1] is the value of switch j

    def satisfied(lits):
        return any(planted[abs(l) - 1] == (1 if l > 0 else 0) for l in lits)

    rules, seen = [], set()
    while len(rules) < m:
        switches = sorted(rng.sample(range(1, n + 1), 3))  # three different switches
        lits = tuple(j if rng.random() < 0.5 else -j for j in switches)
        if lits in seen or not satisfied(lits):            # keep only rules the plant satisfies
            continue
        seen.add(lits)
        rules.append(lits)
    rng.shuffle(rules)

    for no, lits in enumerate(rules, start=1):
        rows["safety_rules"].append([cid, no, *lits])
    for j in range(1, n + 1):
        rows["safety_planted"].append([cid, j, planted[j - 1]])
    info["safety_vars"] = n
