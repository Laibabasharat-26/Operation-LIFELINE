"""Radio patterns module (sheet: radio_patterns).

Six patterns of lengths 2, 4, 8, 12, 20, 40 with their true overlapping counts.
At least two patterns occur and at least one does not.
"""
import random
from radio_log import ALPHABET

PATTERN_LENGTHS = [2, 4, 8, 12, 20, 40]


def count_overlapping(text, pat):
    """Naive scan: try every start position, overlaps included."""
    m = len(pat)
    first = pat[0]
    count = 0
    for i in range(len(text) - m + 1):
        if text[i] == first and text[i:i + m] == pat:
            count += 1
    return count


def find_absent(rng, log, length, tries=40):
    """A string of this length that does not occur in the log (None if not found)."""
    for t in range(tries):
        if t % 2 == 0:                                 # purely random string
            cand = "".join(rng.choices(ALPHABET, k=length))
        else:                                          # near miss: real text, one symbol changed
            pos = rng.randrange(len(log) - length + 1)
            chars = list(log[pos:pos + length])
            i = rng.randrange(length)
            chars[i] = rng.choice([c for c in ALPHABET if c != chars[i]])
            cand = "".join(chars)
        if count_overlapping(log, cand) == 0:
            return cand
    return None


def make_patterns(cid, log, rows, info):
    rng = random.Random(f"{cid}-radio-patterns")
    while True:
        present = set(rng.sample(range(6), rng.randint(2, 4)))   # the ones we try to make occur
        pats = []
        for i, length in enumerate(PATTERN_LENGTHS):
            if i in present:
                pos = rng.randrange(len(log) - length + 1)
                pats.append(log[pos:pos + length])               # a real piece of the log
            else:
                p = find_absent(rng, log, length)
                if p is None:                                    # cannot find one: use a real piece
                    pos = rng.randrange(len(log) - length + 1)
                    p = log[pos:pos + length]
                pats.append(p)
        counts = [count_overlapping(log, p) for p in pats]
        if sum(1 for c in counts if c > 0) >= 2 and sum(1 for c in counts if c == 0) >= 1:
            break
    for no, (p, c) in enumerate(zip(pats, counts)):
        rows["radio_patterns"].append([cid, no, p, c])
