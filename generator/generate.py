import math
import random
from collections import deque
from openpyxl import Workbook
import radio_log
import radio_patterns
from traps import (greedy_fails, make_trap47, make_trap46, make_trap48_roads,
                   shortest_costlier, make_trap49_log, make_trap49_patterns)
from variety import check_no_equal_modules
import radio_reports
import sensors
import safety
import rations
import windows
import incidents
import sites
import chains
import claims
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


def make_crates(cid, rng, tier, scenario, rows, info, need_greedy_fail=False):
    n = rng.randint(*RANGES[tier]["crates"])
    while True:  # generate, check, repeat until the signature rules hold
        cats = rng.choices(range(5), weights=CAT_WEIGHTS[scenario], k=n)
        if scenario == 6:
            expiries = [rng.randint(0, 300) if rng.random() < 0.65
                        else rng.randint(301, 999) for _ in range(n)]
        else:
            expiries = [rng.randint(0, 999) for _ in range(n)]
        if not crates_ok(scenario, cats, expiries):
            continue

        weights = [rng.randint(1, 20) for _ in range(n)]
        values = [rng.randint(10, 100) for _ in range(n)]
        # capacity: 15% to 65% of total weight (inside the allowed 10% to 70%)
        capacity = max(1, round(sum(weights) * rng.uniform(0.15, 0.65)))
        if need_greedy_fail and not greedy_fails(weights, values, capacity):
            continue
        break

    serials = rng.sample(range(10_000_000, 100_000_000), n)  # all distinct
    for i in range(n):
        rows["crates"].append([cid, i + 1, cats[i], weights[i], values[i],
                               expiries[i], serials[i]])
    info["capacity"] = capacity

# ---------- locations ----------
def locations_ok(scenario, types, penalties):
    V = len(types)
    if scenario == 1 and sum(1 for p in penalties if p >= 2) / V < 0.40:
        return False
    if scenario == 3 and types.count("S") / V < 0.25:
        return False
    return True


def make_locations(cid, rng, tier, scenario, rows, info, v_range=None):
    V = rng.randint(*(v_range or RANGES[tier]["V"]))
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

    info["penalties"] = penalties
    for i in range(V):
        rows["locations"].append([cid, i, types[i], penalties[i]])

    # three distinct targets: shelters or hospitals, never the HQ
    candidates = [i for i in range(1, V) if types[i] in ("S", "H")]
    info["targets"] = rng.sample(candidates, 3)

# ---------- graph helpers ----------
def cdiv(a, b):
    return -(-a // b)          # ceiling division with whole numbers (no float errors)


def bfs_dist(V, edges, start, blocked=()):
    """Number of roads from start to every location (None = unreachable)."""
    adj = [[] for _ in range(V)]
    for idx, (u, v) in enumerate(edges):
        if idx in blocked:
            continue
        adj[u].append(v)
        adj[v].append(u)
    dist = [None] * V
    dist[start] = 0
    queue = deque([start])
    while queue:
        x = queue.popleft()
        for y in adj[x]:
            if dist[y] is None:
                dist[y] = dist[x] + 1
                queue.append(y)
    return dist


# ---------- roads ----------
def edge_range(scenario, V):
    """Allowed number of roads E, so that the average degree 2E/V fits the study."""
    if scenario == 1:
        lo, hi = cdiv(11 * V, 10), (16 * V) // 10            # degree 2.2 .. 3.2
    elif scenario == 2:
        lo, hi = V, (13 * V) // 10                           # degree 2.0 .. 2.6
    elif scenario == 4:
        lo, hi = cdiv(7 * V, 4), min(3 * V, (26 * V) // 10)  # degree at least 3.5
    elif scenario == 5:
        lo, hi = V - 1, (12 * V) // 10                       # degree at most 2.4
    else:
        lo, hi = cdiv(6 * V, 5), 2 * V
    hi = min(hi, V * (V - 1) // 2)       # cannot have more roads than pairs
    lo = min(lo, hi)
    return lo, hi


def build_edges_general(rng, V, E):
    order = list(range(V))
    rng.shuffle(order)
    edges = set()
    for i in range(1, V):                # random tree: always connected
        a, b = order[i], order[rng.randrange(i)]
        edges.add((min(a, b), max(a, b)))
    while len(edges) < E:                # extra roads
        a, b = rng.randrange(V), rng.randrange(V)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    return sorted(edges)


def build_edges_corridor(rng, V, E, targets):
    """Study 5: one long highway, HQ (location 0) at one end."""
    rest = list(range(1, V))
    rng.shuffle(rest)
    order = [0] + rest
    pos = {node: i for i, node in enumerate(order)}
    far = max(pos[t] for t in targets)
    p = rng.randint(max(1, far // 2), far)   # highway can break between position p-1 and p

    edges = set()
    degree = [0] * V
    for i in range(1, V):
        a, b = order[i - 1], order[i]
        edges.add((min(a, b), max(a, b)))
        degree[a] += 1
        degree[b] += 1
    cut = (min(order[p - 1], order[p]), max(order[p - 1], order[p]))

    tries = 0
    while len(edges) < E and tries < 50 * V:     # short shortcuts only
        tries += 1
        i = rng.randrange(0, V - 2)
        j = i + rng.randint(2, 3)
        if j >= V or (i < p <= j):               # never jump over the cut
            continue
        a, b = order[i], order[j]
        if degree[a] >= 4 or degree[b] >= 4:     # at most 4 roads per location
            continue
        key = (min(a, b), max(a, b))
        if key in edges:
            continue
        edges.add(key)
        degree[a] += 1
        degree[b] += 1
    return sorted(edges), cut


def roads_ok(scenario, V, edges):
    """Signature rules for the road network (whole-number comparisons)."""
    E = len(edges)
    deg = [0] * V
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    dist = bfs_dist(V, edges, 0)
    if None in dist:                     # must be connected before any closure
        return False
    if scenario == 1 and not (22 * V <= 20 * E <= 32 * V):
        return False
    if scenario == 2 and not (20 * V <= 20 * E <= 26 * V):
        return False
    if scenario == 4 and not (20 * E >= 35 * V):
        return False
    if scenario == 5:
        if 20 * E > 24 * V or max(deg) > 4 or max(dist) < V // 4:
            return False
    return True


def make_roads(cid, rng, scenario, info, rows, need_costly=False):
    V = info["V"]
    lo, hi = edge_range(scenario, V)
    while True:                          # generate, check, repeat
        E = rng.randint(lo, hi)
        if scenario == 5:
            edges, cut = build_edges_corridor(rng, V, E, info["targets"])
        else:
            edges, cut = build_edges_general(rng, V, E), None
        if roads_ok(scenario, V, edges):
            break

    rng.shuffle(edges)                   # so road_no does not reveal the structure
    for attempt in range(300):           # variety rule 2: fewest-roads route is not the cheapest
        minutes = [rng.randint(1, 60) for _ in edges]
        if not need_costly or shortest_costlier(V, edges, minutes,
                                                info["penalties"], info["targets"]):
            break
    for no, (u, v) in enumerate(edges):
        rows["roads"].append([cid, no, u, v, minutes[no], rng.randint(1, 100)])
    info["edges"] = edges
    info["cut_road"] = edges.index(cut) if cut else None


# ---------- waves ----------
def make_waves(cid, rng, scenario, info, rows):
    edges = info["edges"]
    E = len(edges)
    n_waves = rng.randint(3, 5) if scenario in (1, 3, 5) else rng.randint(2, 5)
    max_size = max(1, E // 4)
    budget = max(n_waves, E // 2)        # close at most about half of all roads

    order = list(range(E))
    rng.shuffle(order)
    if info["cut_road"] is not None:     # study 5: the broken highway link goes in wave 1
        order.remove(info["cut_road"])
        order.insert(0, info["cut_road"])

    pointer = 0
    closed = set()
    for w in range(1, n_waves + 1):
        waves_left = n_waves - w         # each later wave still needs 1 road
        size = rng.randint(1, max_size)
        size = max(1, min(size, budget - pointer - waves_left))
        for road in order[pointer:pointer + size]:
            rows["waves"].append([cid, w, road])
            closed.add(road)
        pointer += size
    info["closed"] = closed

    if scenario == 5:                    # safety check: a target must be cut off
        dist = bfs_dist(info["V"], edges, 0, closed)
        assert any(dist[t] is None for t in info["targets"]), "study 5 rule failed"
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

        if k == 46:
            make_trap46(cid, rng, rows, info)
        elif k == 47:
            make_trap47(cid, rng, rows, info)
        else:
            make_crates(cid, rng, tier, scenario, rows, info,
                        need_greedy_fail=(tier == "S" and k % 3 == 0))
        make_locations(cid, rng, tier, scenario, rows, info,
                       v_range=(1500, 3000) if k == 48 else None)
        if k == 48:
            make_trap48_roads(cid, rng, rows, info)
        else:
            make_roads(cid, rng, scenario, info, rows,
                       need_costly=(tier == "S" and k % 3 == 0))
        make_waves(cid, rng, scenario, info, rows)
        if k == 49:
            radio_log.make_radio_log(cid, tier, scenario, rows, info,
                                     log=make_trap49_log(rng))
            make_trap49_patterns(cid, info["log"], rows, info)
        else:
            radio_log.make_radio_log(cid, tier, scenario, rows, info)
            radio_patterns.make_patterns(cid, info["log"], rows, info)
        radio_reports.make_reports(cid, tier, info["log"], rows, info)
        sensors.make_sensors(cid, tier, rows, info)
        safety.make_safety(cid, k, tier, rows, info)
        rations.make_rations(cid, tier, rows, info)
        windows.make_windows(cid, tier, scenario, rows, info)
        incidents.make_incidents(cid, tier, scenario, rows, info)
        sites.make_sites(cid, tier, rows, info)
        chains.make_pipeline(cid, tier, rows, info)
        chains.make_drum(cid, tier, rows, info)
        if tier == "S":                                  # claims exist on tier S only
            claims.make_claims(cid, rows, info)


    

        infos[cid] = (k, tier, scenario, info)
        print(cid, "tier", tier, "scenario", scenario,
        "V =", info["V"], "E =", len(info["edges"]),
        "avg degree =", round(2 * len(info["edges"]) / info["V"], 2),
        "closed =", len(info["closed"]))

    # one row per case; columns not generated yet stay empty for now
    for cid, (k, tier, scenario, info) in infos.items():
        t = info["targets"]
        rows["cases"].append([cid, SEED, k, tier, scenario, info["capacity"],
                        t[0], t[1], t[2],
                        info.get("edit_bound"), info.get("tour_length"),
                        info.get("sensor_nodes"), info.get("sensor_k"),
                        info.get("safety_vars"), info.get("rations_target")])

    problems = check_no_equal_modules(rows)
    assert not problems, "variety rule 4 failed: " + "; ".join(problems)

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