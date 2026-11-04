"""Incidents module (sheet: incidents).

alarm_id runs 1, 2, ...; tick starts at 0 and never decreases; priority 1..10.
Tiers M, L (and X, which uses the L ranges): alarms per tick = count / (last tick + 1)
between 1.2 and 1.8, and at least 6 distinct priorities including 1.
Study 4 (urban flash flood): at least 1.5 alarms per tick on M and L.
Study 2 (mountain earthquake): mean priority at least 6.0.
All comparisons use whole numbers only.
"""
import random

ALARM_COUNT = {"S": (10, 40), "M": (200, 1000), "L": (2000, 5000), "X": (2000, 5000)}

# chance of priority 1..10
PRIORITY_WEIGHTS = {
    2: [1, 1, 2, 3, 5, 8, 12, 15, 18, 20],   # aftershock bursts: urgent calls dominate
    "default": [10] * 10,
}


def tick_range(n, scenario, tier):
    """Allowed number of ticks T (= last tick + 1) for n alarms, as whole numbers."""
    if tier == "S":
        return max(1, n // 3), n                      # no rate rule on tier S
    lo = -(-5 * n // 9)                               # n / T <= 1.8  <=>  5n <= 9T
    hi = (5 * n) // 6                                 # n / T >= 1.2  <=>  5n >= 6T
    if scenario == 4:
        hi = (2 * n) // 3                             # n / T >= 1.5  <=>  2n >= 3T
    return lo, hi


def make_ticks(rng, n, T, scenario):
    """n non-decreasing ticks in 0..T-1; tick 0 and tick T-1 both occur."""
    weights = [1] * T
    if scenario == 2:                                 # bursts after each aftershock
        for _ in range(rng.randint(3, 6)):
            centre = rng.randrange(T)
            for d in range(0, 6):
                if centre + d < T:
                    weights[centre + d] += 12 - 2 * d
    ticks = [0, T - 1] if T > 1 else [0, 0]
    ticks += rng.choices(range(T), weights=weights, k=n - 2)
    return sorted(ticks)


def incidents_ok(scenario, tier, prios):
    n = len(prios)
    if scenario == 2 and sum(prios) < 6 * n:          # mean priority >= 6.0
        return False
    if tier != "S":
        if 1 not in prios or len(set(prios)) < 6:
            return False
    return True


def make_incidents(cid, tier, scenario, rows, info):
    rng = random.Random(f"{cid}-incidents")
    n = rng.randint(*ALARM_COUNT[tier])
    lo, hi = tick_range(n, scenario, tier)
    T = rng.randint(lo, hi)
    ticks = make_ticks(rng, n, T, scenario)
    weights = PRIORITY_WEIGHTS.get(scenario, PRIORITY_WEIGHTS["default"])
    while True:                                       # generate, check, repeat
        prios = rng.choices(range(1, 11), weights=weights, k=n)
        if incidents_ok(scenario, tier, prios):
            break
    for alarm_id, (t, p) in enumerate(zip(ticks, prios), start=1):
        rows["incidents"].append([cid, alarm_id, t, p])
    info["alarms"] = n
    info["alarm_ticks"] = T
