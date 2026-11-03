"""Radio reports module (sheets: radio_reports, and edit_bound in cases).

Two reports over the alphabet. report_b is report_a after random insertions,
deletions and replacements. The true minimum number of edits is computed with
our own dynamic programme, and edit_bound is set at or above it.
"""
import random
from radio_log import ALPHABET

REPORT_LEN = {"S": (10, 30), "M": (30, 150), "L": (200, 1000), "X": (200, 1000)}


def edit_distance(a, b):
    """Minimum insertions, deletions and replacements turning a into b (rolling-row DP)."""
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1,          # delete a[i-1]
                         cur[j - 1] + 1,       # insert b[j-1]
                         prev[j - 1] + cost)   # replace (or keep)
        prev = cur
    return prev[len(b)]


def mutate(rng, s, lo, hi):
    chars = list(s)
    for _ in range(rng.randint(max(1, len(s) // 10), max(2, len(s) // 3))):
        op = rng.choice("idr")
        if op == "i" or not chars:
            chars.insert(rng.randint(0, len(chars)), rng.choice(ALPHABET))
        elif op == "d":
            del chars[rng.randrange(len(chars))]
        else:
            i = rng.randrange(len(chars))
            chars[i] = rng.choice([c for c in ALPHABET if c != chars[i]])
    while len(chars) > hi:                        # keep the length inside the tier range
        del chars[rng.randrange(len(chars))]
    while len(chars) < lo:
        chars.append(rng.choice(ALPHABET))
    return "".join(chars)


def make_reports(cid, tier, log, rows, info):
    rng = random.Random(f"{cid}-radio-reports")
    lo, hi = REPORT_LEN[tier]
    n = rng.randint(lo, hi)
    pos = rng.randrange(len(log) - n + 1)
    a = log[pos:pos + n]                                 # report_a is a piece of the radio log
    b = mutate(rng, a, lo, hi)
    d = edit_distance(a, b)                              # the true minimum
    bound = min(len(a) + len(b), d + rng.randint(0, 3))  # at least d, at most len(a)+len(b)
    rows["radio_reports"].append([cid, a, b])
    info["edit_bound"] = bound
    info["edit_true"] = d                                # for our own checks only
