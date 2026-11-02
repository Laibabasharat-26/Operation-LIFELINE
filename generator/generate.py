import math
import random
from openpyxl import Workbook

SEED = 14  # group number


# ---------- the 20 sheets, in the required order, with exact headers ----------
SHEETS = {
    "cases": ["case_id", "group_seed", "case_no", "tier", "scenario", "capacity",
              "target_0", "target_1", "target_2", "edit_bound", "tour_length",
              "sensor_nodes", "sensor_k", "safety_vars", "rations_target"],
    "crates": ["case_id", "crate_id", "cat", "weight", "value", "expiry", "serial"],
    "locations": ["case_id", "loc_id", "type", "penalty"],
    "roads": ["case_id", "road_no", "u", "v", "minutes", "cable"],
    "waves": ["case_id", "wave_no", "road_no"],
    "radio_log": ["case_id", "part", "text"],
    "radio_patterns": ["case_id", "pattern_no", "pattern", "count"],
    "radio_reports": ["case_id", "report_a", "report_b"],
    "windows": ["case_id", "window_id", "start", "finish", "value"],
    "incidents": ["case_id", "alarm_id", "tick", "priority"],
    "sites": ["case_id", "site_no", "x", "y"],
    "tour": ["case_id", "step", "site_no"],
    "pipeline_dims": ["case_id", "idx", "dim"],
    "drum_prices": ["case_id", "length", "price"],
    "sensor_edges": ["case_id", "u", "v"],
    "sensor_cover": ["case_id", "node"],
    "safety_rules": ["case_id", "rule_no", "lit_1", "lit_2", "lit_3"],
    "safety_planted": ["case_id", "switch", "value"],
    "rations": ["case_id", "item", "value", "planted"],
    "claims": ["case_id", "cargo_opt", "window_count_opt", "window_value_opt",
               "drum_opt", "tour_opt", "cover_min"],
}


# ---------- case plan ----------
def tier_of(k):
    if k <= 19:
        return "S"
    if k <= 39:
        return "M"
    if k <= 45:
        return "L"
    return "X"


def scenario_of(k):
    return (k % 6) + 1


def case_id_of(k):
    return f"{SEED}-{k:02d}"


def rng_for(k):
    # all randomness for case k comes from the seed and the case number
    return random.Random(f"{SEED}-{k}")


# ---------- sizes by tier ----------
# (tier X uses tier L ranges; the trap cases 46-49 get special handling later)
RANGES = {
    "S": {"crates": (8, 20),     "V": (6, 12)},
    "M": {"crates": (40, 200),   "V": (30, 150)},
    "L": {"crates": (500, 1500), "V": (500, 2000)},
    "X": {"crates": (500, 1500), "V": (500, 2000)},
}

# chance of each crate category (0 Food, 1 Water, 2 Medicine, 3 Tool, 4 Rare), per case study
CAT_WEIGHTS = {
    1: [40, 30, 10, 10, 10],   # food + water high
    2: [10, 10, 30, 30, 20],   # medicine + tools high
    3: [20, 20, 20, 20, 20],
    4: [15, 15, 15, 15, 40],   # rare high
    5: [20, 20, 20, 20, 20],
    6: [10, 35, 35, 10, 10],   # water + medicine high
}


# ---------- crates ----------
def crates_ok(scenario, cats, expiries):
    """Signature rules for the crates of one case."""
    n = len(cats)

    def share(group):
        return sum(1 for c in cats if c in group) / n

    if scenario == 1 and share((0, 1)) < 0.55:
        return False
    if scenario == 2 and share((2, 3)) < 0.45:
        return False
    if scenario == 4 and share((4,)) < 0.10:
        return False
    if scenario == 6:
        if share((1, 2)) < 0.55:
            return False
        if sum(1 for e in expiries if e <= 300) < n / 2:
            return False
    return True


def make_crates(cid, rng, tier, scenario, rows, info):
    n = rng.randint(*RANGES[tier]["crates"])
    while True:  # generate, check, repeat until the signature rules hold
        cats = rng.choices(range(5), weights=CAT_WEIGHTS[scenario], k=n)
        if scenario == 6:
            expiries = [rng.randint(0, 300) if rng.random() < 0.65
                        else rng.randint(301, 999) for _ in range(n)]
        else:
            expiries = [rng.randint(0, 999) for _ in range(n)]
        if crates_ok(scenario, cats, expiries):
            break

    serials = rng.sample(range(10_000_000, 100_000_000), n)  # all distinct
    total_weight = 0
    for i in range(n):
        weight = rng.randint(1, 20)
        value = rng.randint(10, 100)
        total_weight += weight
        rows["crates"].append([cid, i + 1, cats[i], weight, value, expiries[i], serials[i]])

    # capacity: 15% to 65% of total weight (inside the allowed 10% to 70%)
    info["capacity"] = max(1, round(total_weight * rng.uniform(0.15, 0.65)))


# ---------- locations ----------
def locations_ok(scenario, types, penalties):
    V = len(types)
    if scenario == 1 and sum(1 for p in penalties if p >= 2) / V < 0.40:
        return False
    if scenario == 3 and types.count("S") / V < 0.25:
        return False
    return True


def make_locations(cid, rng, tier, scenario, rows, info):
    V = rng.randint(*RANGES[tier]["V"])
    info["V"] = V

    # how many shelters and hospitals
    if scenario == 3:
        n_s = math.ceil(0.30 * V)           # a port city: lots of shelters
    else:
        n_s = max(1, round(0.20 * V))
    n_h = max(1, round(0.15 * V))
    while n_s + n_h < 3:                    # need 3 distinct targets
        n_h += 1
    while n_s + n_h > V - 1:                # keep room for the HQ
        n_h -= 1

    # penalty chances for 0, 1, 2, 4, 6
    penalty_weights = [10, 20, 25, 25, 20] if scenario == 1 else [30, 30, 20, 12, 8]

    while True:
        others = ["S"] * n_s + ["H"] * n_h + ["J"] * (V - 1 - n_s - n_h)
        rng.shuffle(others)
        types = ["D"] + others                              # location 0 is the HQ
        penalties = [0] + rng.choices([0, 1, 2, 4, 6], weights=penalty_weights, k=V - 1)
        if locations_ok(scenario, types, penalties):
            break

    for i in range(V):
        rows["locations"].append([cid, i, types[i], penalties[i]])

    # three distinct targets: shelters or hospitals, never the HQ
    candidates = [i for i in range(1, V) if types[i] in ("S", "H")]
    info["targets"] = rng.sample(candidates, 3)


# ---------- main ----------
def main():
    rows = {name: [] for name in SHEETS}
    infos = {}   # extra values for the "cases" sheet, filled in by the modules

    for k in range(50):
        cid = case_id_of(k)
        rng = rng_for(k)
        tier = tier_of(k)
        scenario = scenario_of(k)
        info = {}

        make_crates(cid, rng, tier, scenario, rows, info)
        make_locations(cid, rng, tier, scenario, rows, info)
        # later: roads, waves, radio, windows, ... (traps 46-49 get special code)

        infos[cid] = (k, tier, scenario, info)
        print(cid, "tier", tier, "scenario", scenario,
              "V =", info["V"], "capacity =", info["capacity"])

    # one row per case; columns not generated yet stay empty for now
    for cid, (k, tier, scenario, info) in infos.items():
        t = info["targets"]
        rows["cases"].append([cid, SEED, k, tier, scenario, info["capacity"],
                              t[0], t[1], t[2],
                              None, None, None, None, None, None])

    wb = Workbook()
    wb.remove(wb.active)
    for name, headers in SHEETS.items():
        ws = wb.create_sheet(name)
        ws.append(headers)
        for r in rows[name]:
            ws.append(r)
    wb.save("cases.xlsx")
    print("Saved cases.xlsx")


if __name__ == "__main__":
    main()