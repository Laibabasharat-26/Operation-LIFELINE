"""Windows module (sheet: windows).

Rescue windows are intervals in a 1440-minute day.
Rules: 0 <= start < finish <= 1440, duration 5..480, value 1..100.
With 8 or more windows at least two pairs touch (one finishes when the other starts).
Study 3 (coastal cyclone, "rescue windows are short and overlap"): every window
overlaps at least 2 others on average.
"""
import random
from bisect import bisect_right
from collections import Counter

WINDOW_COUNT = {"S": (8, 20), "M": (50, 300), "L": (1000, 3000), "X": (1000, 3000)}
DAY = 1440
MIN_DUR, MAX_DUR = 5, 480


def touching_pairs(wins):
    """Pairs (a, b) with a.finish == b.start. wins = list of (start, finish, value)."""
    starts = Counter(s for s, f, v in wins)
    return sum(starts[f] for s, f, v in wins)


def overlapping_pairs(wins):
    """Pairs that share positive time (touching is NOT overlap).

    Every pair that does not overlap has one window finishing at or before the other
    starts, and that is counted exactly once below, so overlaps = all pairs - those.
    """
    finishes = sorted(f for s, f, v in wins)
    n = len(wins)
    apart = sum(bisect_right(finishes, s) for s, f, v in wins)   # windows ending <= s
    return n * (n - 1) // 2 - apart


def windows_ok(scenario, wins):
    n = len(wins)
    if n >= 8 and touching_pairs(wins) < 2:
        return False
    if scenario == 3 and overlapping_pairs(wins) < n:   # average overlaps 2*pairs/n >= 2
        return False
    return True


def random_window(rng, scenario):
    if scenario == 3:                                    # short windows, squeezed together
        dur = rng.randint(30, 240)
        start = rng.randint(0, 900)
    else:
        dur = rng.randint(MIN_DUR, MAX_DUR)
        start = rng.randint(0, DAY - dur)
    start = min(start, DAY - dur)
    return (start, start + dur, rng.randint(1, 100))


def build_windows(rng, n, scenario):
    wins = []
    pairs = rng.randint(2, 4) if n >= 8 else 0           # planted touching pairs
    while len(wins) < n - pairs:
        wins.append(random_window(rng, scenario))
    for _ in range(pairs):                               # b starts exactly when a finishes
        for _try in range(100):
            a = rng.choice(wins)
            room = DAY - a[1]
            if room >= MIN_DUR:
                dur = rng.randint(MIN_DUR, min(MAX_DUR, room))
                wins.append((a[1], a[1] + dur, rng.randint(1, 100)))
                break
        else:                                            # no window had room: end one at a start
            a = rng.choice(wins)
            dur = rng.randint(MIN_DUR, min(MAX_DUR, max(MIN_DUR, a[0])))
            wins.append((max(0, a[0] - dur), a[0], rng.randint(1, 100)))
    while len(wins) < n:                                 # safety net (not normally needed)
        wins.append(random_window(rng, scenario))
    rng.shuffle(wins)                                    # ids must not reveal the order
    return wins


def make_windows(cid, tier, scenario, rows, info):
    rng = random.Random(f"{cid}-windows")
    n = rng.randint(*WINDOW_COUNT[tier])
    while True:                                          # generate, check, repeat
        wins = build_windows(rng, n, scenario)
        if windows_ok(scenario, wins):
            break
    for wid, (s, f, v) in enumerate(wins, start=1):
        rows["windows"].append([cid, wid, s, f, v])
    info["windows"] = wins                               # used by the claims module
