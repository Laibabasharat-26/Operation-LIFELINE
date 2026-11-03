"""Radio log module (sheet: radio_log)

Builds one log string per case over the 38-symbol alphabet, checks the study
rules, and splits it into parts of at most 10,000 symbols.
"""
import random

ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")   # exactly 38 symbols
assert len(ALPHABET) == 38
WORD_SYMBOLS = ALPHABET[:36]                                  # letters and digits only

LOG_LEN = {"S": (200, 500), "M": (2000, 10000),
           "L": (20000, 100000), "X": (20000, 100000)}        # X uses the L ranges
PART_MAX = 10_000


def build_log(rng, tier, scenario, n=None):
    """One candidate log. Study rules are checked by log_ok()."""
    if n is None:
        n = rng.randint(*LOG_LEN[tier])

    if scenario == 3:
        # coastal cyclone: "the radio is full of noise" -> mostly random symbols
        return "".join(rng.choices(ALPHABET, k=n))

    if scenario == 6:
        # outbreak camp: "radio beacons repeat the same messages"
        # beacons are short messages that lean on one symbol, so that symbol dominates
        dominant = rng.choice(ALPHABET)
        beacons = []
        for _ in range(rng.randint(3, 5)):
            length = rng.randint(6, 12)
            beacons.append("".join(dominant if rng.random() < 0.45 else rng.choice(ALPHABET)
                                   for _ in range(length)))
        out, size = [], 0
        while size < n:
            if rng.random() < 0.93:
                piece = rng.choice(beacons)
            else:                                   # a little noise between beacons
                piece = "".join(rng.choices(ALPHABET, k=rng.randint(1, 3)))
            out.append(piece)
            size += len(piece)
        return "".join(out)[:n]

    # all other studies: ordinary traffic = words from a small vocabulary
    vocab = ["".join(rng.choices(WORD_SYMBOLS, k=rng.randint(3, 8)))
             for _ in range(rng.randint(12, 30))]
    out, size = [], 0
    while size < n:
        piece = rng.choice(vocab) + rng.choice("_-")
        out.append(piece)
        size += len(piece)
    return "".join(out)[:n]


def log_ok(scenario, log):
    if set(log) - set(ALPHABET):
        return False
    if scenario == 3 and len(set(log)) < 30:          # at least 30 of the 38 symbols
        return False
    if scenario == 6:                                 # one symbol at least 25% of the log
        top = max(log.count(c) for c in set(log))
        if 4 * top < len(log):
            return False
    return True


def split_parts(log):
    return [log[i:i + PART_MAX] for i in range(0, len(log), PART_MAX)]


def make_radio_log(cid, tier, scenario, rows, info, log=None):
    """Pass log=... to supply your own log (for example the trap 49 log)."""
    rng = random.Random(f"{cid}-radio-log")
    if log is None:
        while True:                                   # generate, check, repeat
            log = build_log(rng, tier, scenario)
            if log_ok(scenario, log):
                break
    for part, text in enumerate(split_parts(log), start=1):
        rows["radio_log"].append([cid, part, text])
    info["log"] = log                                  # used by patterns and reports
