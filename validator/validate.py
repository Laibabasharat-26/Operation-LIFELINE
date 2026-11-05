"""LIFELINE validator (Iteration 1).

Reads cases.xlsx only and recomputes everything it checks. It does not import
the generator and does not trust any field the generator wrote.

Run from the project root:   python validator\\validate.py cases.xlsx

Checks (each one registered in the CHECKS list):
  V1 ids, tiers, cell types     V2 ranges             V3 ids and references   V4 network and waves
  V5a pattern counts, edit_bound            V5b tier S claims
  V6a cover, safety assignment, rations     V6b planted tour
  V2b windows, alarms, drum rules           V7a / V7b signature rules of studies 1-3 / 4-6
  V8 the four trap cases                    variety rules across the 50 cases

Two ways to run (from the project root):
  python validator/validate.py cases.xlsx                  strict: all 50 cases and the variety rules
  python validator/validate.py FILE.xlsx --allow-partial   for the small broken-copy tests: any number
                                                           of cases, variety rules skipped
"""
import heapq
import re
import sys
from collections import deque
from fractions import Fraction
from openpyxl import load_workbook

ALLOW_PARTIAL = "--allow-partial" in sys.argv     # test files hold only a few cases

# ---------------------------------------------------------------- the spec
# The 20 sheets and their headers, copied from Section 3 of the project statement.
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
TEXT_COLUMNS = {"case_id", "tier", "type", "text", "pattern", "report_a", "report_b"}
ALPHABET = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")          # 38 symbols
PENALTIES = {0, 1, 2, 4, 6}
PATTERN_LENGTHS = [2, 4, 8, 12, 20, 40]

# Sizes by tier: (tier S, tier M, tier L). Tier X uses the tier L ranges.
SIZES = {
    "crates": ((8, 20), (40, 200), (500, 1500)),
    "locations": ((6, 12), (30, 150), (500, 2000)),
    "waves": ((2, 5), (2, 5), (2, 5)),
    "log symbols": ((200, 500), (2000, 10000), (20000, 100000)),
    "report length": ((10, 30), (30, 150), (200, 1000)),
    "windows": ((8, 20), (50, 300), (1000, 3000)),
    "alarms": ((10, 40), (200, 1000), (2000, 5000)),
    "sites": ((5, 9), (10, 16), (200, 500)),
    "pipeline stages": ((4, 8), (15, 60), (100, 300)),
    "drum length": ((5, 14), (40, 200), (500, 2000)),
    "sensor nodes": ((6, 14), (20, 40), (100, 400)),
    "safety switches": ((6, 15), (20, 50), (20, 50)),
    "rations": ((8, 20), (24, 40), (50, 100)),
}
# The four trap cases change one range each (Section 2).
TRAP_SIZES = {(46, "crates"): (1500, 3000), (47, "crates"): (12, 60),
              (48, "locations"): (1500, 3000), (49, "log symbols"): (50000, 100000)}


def tier_of(k):
    return "S" if k <= 19 else "M" if k <= 39 else "L" if k <= 45 else "X"


def limits(name, k):
    if (k, name) in TRAP_SIZES:
        return TRAP_SIZES[(k, name)]
    return SIZES[name]["SML".index(tier_of(k)) if tier_of(k) != "X" else 2]


# ---------------------------------------------------------------- loading
class Data:
    def __init__(self, path):
        wb = load_workbook(path, read_only=True)
        self.sheet_names = list(wb.sheetnames)
        self.headers, self.raw, self.by_case = {}, {}, {}
        for ws in wb:
            rows = list(ws.iter_rows(values_only=True))
            self.headers[ws.title] = list(rows[0]) if rows else []
            self.raw[ws.title] = rows[1:]
            groups = {}
            for r in rows[1:]:
                groups.setdefault(r[0] if r else None, []).append(r)
            self.by_case[ws.title] = groups

    def table(self, sheet, cid):
        """Rows of one sheet for one case, as dictionaries (spec headers)."""
        return [dict(zip(SHEETS[sheet], r)) for r in self.by_case.get(sheet, {}).get(cid, [])]

    def case_ids(self):
        return sorted(k for k in self.by_case.get("cases", {}) if k is not None)


# ---------------------------------------------------------------- small helpers
def graph_edges(roads, V):
    """Roads whose ends exist, as (u, v, minutes)."""
    return [(r["u"], r["v"], r["minutes"]) for r in roads
            if isinstance(r["u"], int) and isinstance(r["v"], int)
            and 0 <= r["u"] < V and 0 <= r["v"] < V and isinstance(r["minutes"], int)]


def bfs_hops(V, edges, source=0):
    adj = [[] for _ in range(V)]
    for u, v, _ in edges:
        adj[u].append(v)
        adj[v].append(u)
    hops = [None] * V
    hops[source] = 0
    queue = deque([source])
    while queue:
        x = queue.popleft()
        for y in adj[x]:
            if hops[y] is None:
                hops[y] = hops[x] + 1
                queue.append(y)
    return hops


def route_costs(V, edges, penalties, source=0):
    """Cheapest cost (Dijkstra) and cheapest cost among fewest-road routes.
    The cost of the step u -> v is minutes + penalty of v."""
    adj = [[] for _ in range(V)]
    for u, v, m in edges:
        adj[u].append((v, m + penalties[v]))
        adj[v].append((u, m + penalties[u]))
    inf = float("inf")
    cheap = [inf] * V
    cheap[source] = 0
    heap = [(0, source)]
    while heap:
        d, x = heapq.heappop(heap)
        if d > cheap[x]:
            continue
        for y, c in adj[x]:
            if d + c < cheap[y]:
                cheap[y] = d + c
                heapq.heappush(heap, (d + c, y))
    hops = [None] * V
    hops[source] = 0
    fewest = [inf] * V
    fewest[source] = 0
    queue = deque([source])
    while queue:                        # layer by layer, so fewest[x] is final when x is popped
        x = queue.popleft()
        for y, c in adj[x]:
            if hops[y] is None:
                hops[y] = hops[x] + 1
                queue.append(y)
            if hops[y] == hops[x] + 1 and fewest[x] + c < fewest[y]:
                fewest[y] = fewest[x] + c
    return hops, cheap, fewest


def knapsack_best(weights, values, capacity):
    best = [0] * (capacity + 1)
    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    return best[capacity]


def is_monotone(seq):
    return all(a <= b for a, b in zip(seq, seq[1:])) or all(a >= b for a, b in zip(seq, seq[1:]))


# ---------------------------------------------------------------- workbook-level checks (V1)
def check_workbook(D):
    """Problems that belong to the whole file, not to one case."""
    out = []
    if D.sheet_names != list(SHEETS):
        missing = [s for s in SHEETS if s not in D.sheet_names]
        extra = [s for s in D.sheet_names if s not in SHEETS]
        out.append(f"V1: sheets are not exactly the 20 required, in order "
                   f"(missing {missing}, extra {extra})")
    for name, expected in SHEETS.items():
        if name in D.headers and D.headers[name] != expected:
            out.append(f"V1: sheet {name}: header is {D.headers[name]}, expected {expected}")
    ids = D.case_ids()
    if not ALLOW_PARTIAL and (len(ids) != 50 or len(D.raw.get("cases", [])) != 50):
        out.append(f"V1: expected 50 distinct case_ids in sheet cases, found {len(ids)} "
                   f"({len(D.raw.get('cases', []))} rows)")
    for name in SHEETS:
        if name not in D.raw:
            continue
        unknown = {k for k in D.by_case[name] if k not in ids}
        if unknown:
            out.append(f"V1: sheet {name} has rows for case_ids not in sheet cases: {sorted(map(str, unknown))[:3]}")
        prev = None                       # rows must be sorted by case_id, then by the second column
        for n, r in enumerate(D.raw[name], start=2):
            if r is None or all(x is None for x in r):
                out.append(f"V1: sheet {name} row {n} is empty")
                break
            key = (r[0], r[1] if len(r) > 1 else None)
            try:
                if prev is not None and key < prev:
                    out.append(f"V1: sheet {name} is not sorted by case_id then the second column (row {n})")
                    break
            except TypeError:
                pass
            prev = key
    return out


# ---------------------------------------------------------------- per-case checks
def check_v1(cid, D, c, out):
    """Case id, tier, scenario, and the type of every cell of this case."""
    m = re.fullmatch(r"(\d+)-(\d\d)", str(cid))
    if not m:
        out.append(f"case_id {cid!r} is not <seed>-<two digits>")
        return
    seed, k = int(m.group(1)), int(m.group(2))
    if not 0 <= k <= 49:
        out.append(f"case number {k} is outside 0..49")
        return
    if c["group_seed"] != seed:
        out.append(f"group_seed is {c['group_seed']}, case_id says {seed}")
    if c["case_no"] != k:
        out.append(f"case_no is {c['case_no']}, case_id says {k}")
    if c["tier"] != tier_of(k):
        out.append(f"tier is {c['tier']}, case {k} must be tier {tier_of(k)}")
    if c["scenario"] != k % 6 + 1:
        out.append(f"scenario is {c['scenario']}, case {k} must be study {k % 6 + 1}")
    for sheet, header in SHEETS.items():           # integers are integers, text is plain ASCII
        for r in D.by_case.get(sheet, {}).get(cid, []):
            for name, x in zip(header, r):
                if x is None:
                    out.append(f"sheet {sheet}, column {name}: empty cell")
                elif name in TEXT_COLUMNS:
                    if not isinstance(x, str) or not x.isascii() or x.startswith("="):
                        out.append(f"sheet {sheet}, column {name}: not plain ASCII text ({str(x)[:20]!r})")
                elif not isinstance(x, int) or isinstance(x, bool):
                    out.append(f"sheet {sheet}, column {name}: not an integer ({str(x)[:20]!r})")


def check_v2(cid, D, c, out):
    """Every size and every value is inside its range."""
    k = c["case_no"]

    def size(name, n):
        lo, hi = limits(name, k)
        if not lo <= n <= hi:
            out.append(f"{name}: {n} is outside {lo}..{hi}")

    def inside(what, x, lo, hi):
        if not isinstance(x, int) or not lo <= x <= hi:
            out.append(f"{what}: {x} is outside {lo}..{hi}")

    crates, locs, roads = D.table("crates", cid), D.table("locations", cid), D.table("roads", cid)
    V = len(locs)
    size("crates", len(crates))
    size("locations", V)
    if not V - 1 <= len(roads) <= 3 * V:
        out.append(f"roads: {len(roads)} is outside V-1..3V = {V - 1}..{3 * V}")
    waves = D.table("waves", cid)
    size("waves", len({w["wave_no"] for w in waves}))

    for r in crates:
        inside("crate cat", r["cat"], 0, 4)
        inside("crate weight", r["weight"], 1, 20)
        inside("crate value", r["value"], 10, 100)
        inside("crate expiry", r["expiry"], 0, 999)
        inside("crate serial", r["serial"], 10_000_000, 99_999_999)
    total = sum(r["weight"] for r in crates if isinstance(r["weight"], int))
    cap = c["capacity"]
    if not (isinstance(cap, int) and cap >= 1 and 10 * cap >= total and 10 * cap <= 7 * total):
        out.append(f"capacity {cap} is not 10% to 70% of the total crate weight {total}")

    for r in locs:
        if r["type"] not in ("D", "S", "H", "J"):
            out.append(f"location {r['loc_id']}: type {r['type']!r} is not D, S, H or J")
        if r["penalty"] not in PENALTIES:
            out.append(f"location {r['loc_id']}: penalty {r['penalty']} is not in {sorted(PENALTIES)}")
    if locs and not (locs[0]["loc_id"] == 0 and locs[0]["type"] == "D" and locs[0]["penalty"] == 0):
        out.append("location 0 must be the HQ: type D, penalty 0")
    types = [r["type"] for r in locs]
    if "S" not in types or "H" not in types:
        out.append("there must be at least one shelter (S) and one hospital (H)")

    for r in roads:
        inside("road minutes", r["minutes"], 1, 60)
        inside("road cable", r["cable"], 1, 100)
        if isinstance(r["u"], int) and isinstance(r["v"], int) and not r["u"] < r["v"]:
            out.append(f"road {r['road_no']}: u={r['u']} is not smaller than v={r['v']}")
    if waves:
        sizes = {}
        for w in waves:
            sizes[w["wave_no"]] = sizes.get(w["wave_no"], 0) + 1
        top = max(1, len(roads) // 4)
        for w, n in sorted(sizes.items(), key=lambda t: str(t[0])):
            if not 1 <= n <= top:
                out.append(f"wave {w}: {n} roads, allowed 1..{top}")

    # radio
    parts = sorted(D.table("radio_log", cid), key=lambda r: r["part"])
    log = "".join(p["text"] for p in parts if isinstance(p["text"], str))
    size("log symbols", len(log))
    if set(log) - ALPHABET:
        out.append("radio log uses symbols outside the 38-symbol alphabet")
    if any(len(p["text"]) > 10_000 for p in parts if isinstance(p["text"], str)):
        out.append("a radio log part is longer than 10,000 symbols")
    pats = D.table("radio_patterns", cid)
    if [len(p["pattern"]) for p in pats if isinstance(p["pattern"], str)] != PATTERN_LENGTHS:
        out.append(f"radio_patterns: pattern lengths must be {PATTERN_LENGTHS} in this order")
    for p in pats:
        if isinstance(p["pattern"], str) and set(p["pattern"]) - ALPHABET:
            out.append(f"pattern {p['pattern_no']} uses symbols outside the alphabet")
    for rep in D.table("radio_reports", cid):
        for key in ("report_a", "report_b"):
            if isinstance(rep[key], str):
                size("report length", len(rep[key]))
                if set(rep[key]) - ALPHABET:
                    out.append(f"{key} uses symbols outside the alphabet")
        if isinstance(c["edit_bound"], int) and isinstance(rep["report_a"], str) \
                and not 0 <= c["edit_bound"] <= len(rep["report_a"]) + len(rep["report_b"]):
            out.append(f"edit_bound {c['edit_bound']} is above len(report_a)+len(report_b)")

    # windows, alarms, sites, pipeline, drum
    wins = D.table("windows", cid)
    size("windows", len(wins))
    for w in wins:
        if isinstance(w["start"], int) and isinstance(w["finish"], int):
            if not 0 <= w["start"] < w["finish"] <= 1440:
                out.append(f"window {w['window_id']}: needs 0 <= start < finish <= 1440")
            elif not 5 <= w["finish"] - w["start"] <= 480:
                out.append(f"window {w['window_id']}: duration {w['finish'] - w['start']} is outside 5..480")
        inside("window value", w["value"], 1, 100)
    alarms = D.table("incidents", cid)
    size("alarms", len(alarms))
    for i, a in enumerate(alarms):
        inside("alarm priority", a["priority"], 1, 10)
        if isinstance(a["tick"], int) and (a["tick"] < 0 or (i == 0 and a["tick"] != 0)
                                           or (i > 0 and isinstance(alarms[i - 1]["tick"], int)
                                               and a["tick"] < alarms[i - 1]["tick"])):
            out.append(f"alarm {a['alarm_id']}: tick must start at 0 and never decrease")
    sites = D.table("sites", cid)
    size("sites", len(sites))
    for s in sites:
        inside("site x", s["x"], 0, 999)
        inside("site y", s["y"], 0, 999)
    if len({(s["x"], s["y"]) for s in sites}) != len(sites):
        out.append("two sites are equal")
    dims = D.table("pipeline_dims", cid)
    size("pipeline stages", max(len(dims) - 1, 0))
    for d in dims:
        inside("pipeline dim", d["dim"], 2, 100)
    drum = D.table("drum_prices", cid)
    size("drum length", len(drum))
    for d in drum:
        inside("drum price", d["price"], 1, 500)

    # sensors, safety, rations
    size("sensor nodes", c["sensor_nodes"] if isinstance(c["sensor_nodes"], int) else -1)
    n = c["sensor_nodes"]
    if isinstance(n, int):
        if len(D.table("sensor_edges", cid)) < n - 1:
            out.append(f"sensor_edges: fewer than n-1 = {n - 1} edges")
        if isinstance(c["sensor_k"], int) and not 2 <= c["sensor_k"] <= n // 2:
            out.append(f"sensor_k {c['sensor_k']} is outside 2..n/2")
    nv = c["safety_vars"]
    size("safety switches", nv if isinstance(nv, int) else -1)
    rules = D.table("safety_rules", cid)
    if isinstance(nv, int):
        if not 2 * nv <= len(rules) <= 6 * nv:
            out.append(f"safety_rules: {len(rules)} rules for {nv} switches is outside 2.0 to 6.0 per switch")
        for r in rules:
            lits = [r["lit_1"], r["lit_2"], r["lit_3"]]
            if not all(isinstance(x, int) and x != 0 and abs(x) <= nv for x in lits) \
                    or len({abs(x) for x in lits if isinstance(x, int)}) != 3:
                out.append(f"safety rule {r['rule_no']}: needs three non-zero literals on three different switches")
        for r in D.table("safety_planted", cid):
            if r["value"] not in (0, 1):
                out.append(f"safety_planted switch {r['switch']}: value must be 0 or 1")
    rat = D.table("rations", cid)
    size("rations", len(rat))
    for r in rat:
        inside("ration value", r["value"], 1, 1000)
        if r["planted"] not in (0, 1):
            out.append(f"ration {r['item']}: planted must be 0 or 1")


def consecutive(out, what, values, start):
    values = [v for v in values]
    if values and values != list(range(start, start + len(values))):
        out.append(f"{what} must run {start}, {start + 1}, ... without gaps or repeats")


def check_v3(cid, D, c, out):
    """Identifiers are unique and consecutive; every reference exists."""
    crates, locs, roads = D.table("crates", cid), D.table("locations", cid), D.table("roads", cid)
    V = len(locs)
    consecutive(out, "crate_id", [r["crate_id"] for r in crates], 1)
    serials = [r["serial"] for r in crates]
    if len(set(serials)) != len(serials):
        out.append("crate serials are not distinct")
    consecutive(out, "loc_id", [r["loc_id"] for r in locs], 0)
    consecutive(out, "road_no", [r["road_no"] for r in roads], 0)
    pairs = [(r["u"], r["v"]) for r in roads]
    for r in roads:
        if not (isinstance(r["u"], int) and isinstance(r["v"], int) and 0 <= r["u"] < V and 0 <= r["v"] < V):
            out.append(f"road {r['road_no']}: an end ({r['u']}, {r['v']}) is not a location 0..{V - 1}")
    if len(set(pairs)) != len(pairs):
        out.append("a pair of locations has more than one road")

    targets = [c["target_0"], c["target_1"], c["target_2"]]
    if len(set(targets)) != 3:
        out.append(f"the three targets are not distinct: {targets}")
    kinds = {r["loc_id"]: r["type"] for r in locs}
    for t in targets:
        if t == 0 or t not in kinds:
            out.append(f"target {t} is the HQ or not a location")
        elif kinds[t] not in ("S", "H"):
            out.append(f"target {t} is a {kinds[t]}, it must be a shelter or hospital")

    E = len(roads)
    waves = D.table("waves", cid)
    consecutive(out, "wave_no values", sorted({w["wave_no"] for w in waves}), 1)
    for w in waves:
        if not (isinstance(w["road_no"], int) and 0 <= w["road_no"] < E):
            out.append(f"wave {w['wave_no']}: road {w['road_no']} does not exist")

    consecutive(out, "radio_log part", [r["part"] for r in D.table("radio_log", cid)], 1)
    consecutive(out, "pattern_no", [r["pattern_no"] for r in D.table("radio_patterns", cid)], 0)
    if len(D.table("radio_reports", cid)) != 1:
        out.append("radio_reports must have exactly one row per case")
    consecutive(out, "window_id", [r["window_id"] for r in D.table("windows", cid)], 1)
    consecutive(out, "alarm_id", [r["alarm_id"] for r in D.table("incidents", cid)], 1)
    sites = D.table("sites", cid)
    consecutive(out, "site_no", [r["site_no"] for r in sites], 0)
    for r in D.table("tour", cid):
        if not (isinstance(r["site_no"], int) and 0 <= r["site_no"] < len(sites)):
            out.append(f"tour step {r['step']}: site {r['site_no']} does not exist")
    consecutive(out, "pipeline idx", [r["idx"] for r in D.table("pipeline_dims", cid)], 0)
    consecutive(out, "drum length", [r["length"] for r in D.table("drum_prices", cid)], 1)
    n = c["sensor_nodes"]
    if isinstance(n, int):
        edges = [(r["u"], r["v"]) for r in D.table("sensor_edges", cid)]
        for u, v in edges:
            if not (isinstance(u, int) and isinstance(v, int) and 0 <= u < v < n):
                out.append(f"sensor edge ({u}, {v}) needs 0 <= u < v < {n}")
        if len(set(edges)) != len(edges):
            out.append("a sensor edge is repeated")
        cover = [r["node"] for r in D.table("sensor_cover", cid)]
        if any(not (isinstance(x, int) and 0 <= x < n) for x in cover) or len(set(cover)) != len(cover):
            out.append("sensor_cover has a node that does not exist or is repeated")
    nv = c["safety_vars"]
    if isinstance(nv, int):
        consecutive(out, "safety_planted switch", [r["switch"] for r in D.table("safety_planted", cid)], 1)
    ids = [r["rule_no"] for r in D.table("safety_rules", cid)]
    if len(set(ids)) != len(ids):
        out.append("safety rule_no values are repeated")
    consecutive(out, "ration item", [r["item"] for r in D.table("rations", cid)], 0)
    claims = D.table("claims", cid)
    wanted = 1 if tier_of(c["case_no"]) == "S" else 0
    if len(claims) != wanted:
        out.append(f"claims must have {wanted} row for this case (tier S only), found {len(claims)}")


def check_v4(cid, D, c, out):
    """The network is connected before closures; waves are disjoint and within their size limit."""
    locs, roads = D.table("locations", cid), D.table("roads", cid)
    V = len(locs)
    if V == 0:
        return
    hops = bfs_hops(V, graph_edges(roads, V))
    lost = sum(1 for h in hops if h is None)
    if lost:
        out.append(f"the network is not connected: {lost} locations cannot be reached from the HQ")
    seen = {}
    for w in D.table("waves", cid):
        if w["road_no"] in seen and seen[w["road_no"]] != w["wave_no"]:
            out.append(f"road {w['road_no']} is closed in waves {seen[w['road_no']]} and {w['wave_no']}")
        elif w["road_no"] in seen:
            out.append(f"road {w['road_no']} appears twice in wave {w['wave_no']}")
        seen[w["road_no"]] = w["wave_no"]


def check_v8(cid, D, c, out):
    """The four trap cases (46 to 49)."""
    k = c["case_no"]
    if k < 46:
        return
    if k == 46:
        crates = D.table("crates", cid)
        fields = {"value": [r["value"] for r in crates], "weight": [r["weight"] for r in crates],
                  "expiry": [r["expiry"] for r in crates], "serial": [r["serial"] for r in crates],
                  "value per kg": [Fraction(r["value"], r["weight"]) for r in crates]}
        mono = [name for name, seq in fields.items() if is_monotone(seq)]
        if not 1500 <= len(crates) <= 3000:
            out.append(f"trap 46: {len(crates)} crates, needs 1500..3000")
        if len(mono) < 3:
            out.append(f"trap 46: only {len(mono)} of the 5 fields are monotone ({mono}), needs 3")
    elif k == 47:
        crates = D.table("crates", cid)
        if not 12 <= len(crates) <= 60:
            out.append(f"trap 47: {len(crates)} crates, needs 12..60")
        W = [r["weight"] for r in crates]
        Val = [r["value"] for r in crates]
        cap = c["capacity"]
        order = sorted(range(len(crates)), key=lambda i: (-Fraction(Val[i], W[i]), i))
        left, greedy = cap, 0
        for i in order:                  # decreasing value per kg, skip what does not fit
            if W[i] <= left:
                left -= W[i]
                greedy += Val[i]
        best = knapsack_best(W, Val, cap)
        if 10 * greedy > 6 * best:
            out.append(f"trap 47: greedy reaches {greedy} of the best {best}, which is more than 60%")
    elif k == 48:
        locs, roads = D.table("locations", cid), D.table("roads", cid)
        V = len(locs)
        if not 1500 <= V <= 3000:
            out.append(f"trap 48: {V} locations, needs 1500..3000")
        edges = graph_edges(roads, V)
        hops = bfs_hops(V, edges)
        far = max(h for h in hops if h is not None)
        if far < 500:                    # try a second sweep from the farthest location
            start = hops.index(far)
            far = max(h for h in bfs_hops(V, edges, start) if h is not None)
        if far < 500:
            out.append(f"trap 48: the longest distance found is {far} roads, needs 500")
        pen = [r["penalty"] for r in locs]
        _, cheap, fewest = route_costs(V, edges, pen)
        targets = [c["target_0"], c["target_1"], c["target_2"]]
        if not any(2 * fewest[t] >= 3 * cheap[t] for t in targets):
            out.append("trap 48: no target has every fewest-roads route costing at least 1.5 times the cheapest")
    elif k == 49:
        log = "".join(r["text"] for r in sorted(D.table("radio_log", cid), key=lambda r: r["part"]))
        n = len(log)
        if not 50000 <= n <= 100000:
            out.append(f"trap 49: log has {n} symbols, needs 50000..100000")
        best = 0.0                       # best block of 1..8 symbols: majority symbol in each residue class
        for p in range(1, 9):
            hit = 0
            for r in range(p):
                column = log[r::p]
                hit += max(column.count(s) for s in set(column))
            best = max(best, hit / n)
        if best < 0.90:
            out.append(f"trap 49: only {best:.1%} of the log repeats one block of at most 8 symbols")
        near = 0
        for p in D.table("radio_patterns", cid):
            pat = p["pattern"]
            starts = n - len(pat) + 1
            hits = sum(1 for i in range(starts) if log.startswith(pat[:-1], i))
            if 2 * hits >= starts:
                near += 1
        if near < 4:
            out.append(f"trap 49: only {near} patterns have their first (length-1) symbols matching at half of all starts, needs 4")


# Every check is registered in this list as (label, function). Nobody edits the list itself:
# each owner pastes their function and one CHECKS.append(...) line under their own marker.
CHECKS = [("V1", check_v1), ("V2", check_v2), ("V3", check_v3), ("V4", check_v4),
          ("V8", check_v8)]


# ===== V5a (Anamta): pattern counts, edit_bound =====
def count_overlapping(text, p):
    """Naive scan: try every start position, overlaps included. O(len(text) * len(p))."""
    return sum(1 for i in range(len(text) - len(p) + 1) if text.startswith(p, i))


def edit_distance(a, b):
    """Fewest insertions, deletions and replacements (each costs 1).
    Dynamic programme, O(len(a) * len(b)) time, two rows of memory."""
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cur[j] = min(prev[j] + 1,                          # delete a[i-1]
                         cur[j - 1] + 1,                       # insert b[j-1]
                         prev[j - 1] + (a[i - 1] != b[j - 1]))  # replace or keep
        prev = cur
    return prev[len(b)]


def check_v5a(cid, D, c, out):
    """V5: every pattern count and edit_bound is correct (recomputed from the sheets)."""
    parts = sorted(D.table("radio_log", cid), key=lambda r: r["part"])
    log = "".join(r["text"] for r in parts if isinstance(r["text"], str))
    present = absent = 0
    for p in sorted(D.table("radio_patterns", cid), key=lambda r: r["pattern_no"]):
        if not isinstance(p["pattern"], str) or not p["pattern"]:
            continue
        real = count_overlapping(log, p["pattern"])
        present += real > 0
        absent += real == 0
        if real != p["count"]:
            out.append(f"pattern {p['pattern_no']}: count says {p['count']} but the log has {real} "
                       f"(overlaps included)")
    if present < 2:
        out.append(f"only {present} pattern(s) occur in the log, at least 2 must")
    if absent < 1:
        out.append("every pattern occurs in the log, at least one must not")
    for rep in D.table("radio_reports", cid):
        a, b = rep["report_a"], rep["report_b"]
        if isinstance(a, str) and isinstance(b, str) and isinstance(c["edit_bound"], int):
            true = edit_distance(a, b)
            if not true <= c["edit_bound"] <= len(a) + len(b):
                out.append(f"edit_bound {c['edit_bound']} must be between the true distance {true} "
                           f"and len(a)+len(b) = {len(a) + len(b)}")


CHECKS.append(("V5a", check_v5a))



# ===== V5b (Imtishal): tier S claims =====
def claim_windows(wins):
    """Most compatible windows and best compatible value (touching windows are compatible).
    Weighted interval scheduling on windows sorted by finish: O(n log n)."""
    from bisect import bisect_right
    wins = sorted(wins, key=lambda w: w[1])
    finishes = [w[1] for w in wins]
    count = [0] * (len(wins) + 1)
    value = [0] * (len(wins) + 1)
    for i, (s, f, v) in enumerate(wins, start=1):
        p = bisect_right(finishes, s, 0, i - 1)          # earlier windows that end at or before s
        count[i] = max(count[i - 1], count[p] + 1)
        value[i] = max(value[i - 1], value[p] + v)
    return count[-1], value[-1]


def claim_drum(prices):
    """Best total price for a drum of length L: best[l] = max over the first piece j. O(L^2)."""
    best = [0] * (len(prices) + 1)
    for length in range(1, len(prices) + 1):
        best[length] = max(prices[j - 1] + best[length - j] for j in range(1, length + 1))
    return best[-1]


def claim_tour(pts):
    """Shortest closed Manhattan tour from site 0: try every order of the other sites (at most 8!)."""
    from itertools import permutations
    n = len(pts)
    if n < 2:
        return 0
    d = lambda a, b: abs(pts[a][0] - pts[b][0]) + abs(pts[a][1] - pts[b][1])
    best = None
    for order in permutations(range(1, n)):
        total, cur = 0, 0
        for x in order:
            total += d(cur, x)
            cur = x
        total += d(cur, 0)
        if best is None or total < best:
            best = total
    return best


def claim_cover(n, edges):
    """Fewest nodes touching every sensor edge: try subset sizes in increasing order."""
    from itertools import combinations
    for size in range(n + 1):
        for subset in combinations(range(n), size):
            chosen = set(subset)
            if all(u in chosen or v in chosen for u, v in edges):
                return size
    return n


def check_v5b(cid, D, c, out):
    """V5: the six tier S claims are correct (exhaustive or dynamic programming, written here)."""
    if c["tier"] != "S":
        return
    rows = D.table("claims", cid)
    if len(rows) != 1:
        return                                           # V3 already reports a missing or extra row
    claim = rows[0]
    crates = D.table("crates", cid)
    wins = [(w["start"], w["finish"], w["value"]) for w in D.table("windows", cid)]
    prices = [r["price"] for r in sorted(D.table("drum_prices", cid), key=lambda r: r["length"])]
    pts = [(s["x"], s["y"]) for s in sorted(D.table("sites", cid), key=lambda s: s["site_no"])]
    edges = [(r["u"], r["v"]) for r in D.table("sensor_edges", cid)]
    w_count, w_value = claim_windows(wins)
    real = {
        "cargo_opt": knapsack_best([r["weight"] for r in crates], [r["value"] for r in crates], c["capacity"]),
        "window_count_opt": w_count,
        "window_value_opt": w_value,
        "drum_opt": claim_drum(prices),
        "tour_opt": claim_tour(pts),
        "cover_min": claim_cover(c["sensor_nodes"], edges),
    }
    for name, value in real.items():
        if claim[name] != value:
            out.append(f"claim {name} says {claim[name]}, the exact optimum is {value}")


CHECKS.append(("V5b", check_v5b))


# ===== V6a (Anamta): cover, safety assignment, rations =====
def check_v6a(cid, D, c, out):
    """V6: the planted cover, the planted safety assignment and the planted rations are valid."""
    # ---- sensor cover
    n, k = c["sensor_nodes"], c["sensor_k"]
    cover = [r["node"] for r in D.table("sensor_cover", cid)]
    if isinstance(n, int) and isinstance(k, int):
        if len(cover) != k or len(set(cover)) != k:
            out.append(f"sensor_cover has {len(cover)} rows ({len(set(cover))} distinct), sensor_k is {k}")
        if any(not isinstance(x, int) or not 0 <= x < n for x in cover):
            out.append(f"sensor_cover has a node outside 0..{n - 1}")
        if not 2 <= k <= n / 2:
            out.append(f"sensor_k {k} must satisfy 2 <= k <= n/2 = {n / 2}")
        chosen = set(cover)
        missed = [(r["u"], r["v"]) for r in D.table("sensor_edges", cid)
                  if r["u"] not in chosen and r["v"] not in chosen]
        if missed:
            out.append(f"the planted cover misses {len(missed)} sensor edge(s), for example {missed[:3]}")
    # ---- safety rules against the planted assignment
    nv = c["safety_vars"]
    planted = {r["switch"]: r["value"] for r in D.table("safety_planted", cid)}
    if isinstance(nv, int):
        if sorted(planted) != list(range(1, nv + 1)):
            out.append(f"safety_planted must give a value for every switch 1..{nv}")
        failing = []
        for r in D.table("safety_rules", cid):
            lits = [r["lit_1"], r["lit_2"], r["lit_3"]]
            if not any(isinstance(x, int) and planted.get(abs(x)) == (1 if x > 0 else 0) for x in lits):
                failing.append(r["rule_no"])
        if failing:
            out.append(f"the planted assignment breaks {len(failing)} rule(s), first rule numbers {failing[:5]}")
    # ---- rations
    target = c["rations_target"]
    total = sum(r["value"] for r in D.table("rations", cid) if r["planted"] == 1)
    if not isinstance(target, int) or target <= 0:
        out.append(f"rations_target {target} must be a positive integer")
    elif total != target:
        out.append(f"the planted rations add up to {total}, rations_target is {target}")


CHECKS.append(("V6a", check_v6a))



# ===== V6b (Imtishal): planted tour =====
def tour_distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])           # Manhattan


def check_v6b(cid, D, c, out):
    """V6: the planted tour is valid, its length is right, and on tiers L and X it is no longer
    than the nearest-unvisited-site tour from site 0 (ties: lowest site number)."""
    sites = sorted(D.table("sites", cid), key=lambda s: s["site_no"])
    pts = [(s["x"], s["y"]) for s in sites]
    n = len(pts)
    tour = D.table("tour", cid)
    steps = [t["step"] for t in tour]
    order = [t["site_no"] for t in sorted(tour, key=lambda t: t["step"])]
    if steps != list(range(len(steps))):
        out.append("tour steps must run 0, 1, 2, ... in order")
    if sorted(order) != list(range(n)):
        out.append(f"the tour must visit every site 0..{n - 1} exactly once")
        return
    if order[0] != 0:
        out.append(f"the tour must start at site 0, it starts at site {order[0]}")
    length = sum(tour_distance(pts[order[i]], pts[order[(i + 1) % n]]) for i in range(n))
    if c["tour_length"] != length:
        out.append(f"tour_length says {c['tour_length']}, the closed Manhattan length is {length}")
    if c["tier"] in ("L", "X"):
        seen, cur, nn = {0}, 0, 0
        for _ in range(n - 1):
            nxt = min((j for j in range(n) if j not in seen),
                      key=lambda j: (tour_distance(pts[cur], pts[j]), j))
            nn += tour_distance(pts[cur], pts[nxt])
            seen.add(nxt)
            cur = nxt
        nn += tour_distance(pts[cur], pts[0])
        if length > nn:
            out.append(f"the planted tour ({length}) is longer than the nearest-neighbour tour ({nn})")


CHECKS.append(("V6b", check_v6b))


# ===== V2b: windows, alarms and drum rules that no range check covers =====
def check_v2b(cid, D, c, out):
    """Section 3 rules for windows, alarms and drum prices that no range check covers."""
    # windows: with 8 or more, at least two pairs touch (one finishes when the other starts)
    wins = D.table("windows", cid)
    if len(wins) >= 8:
        starts = {}
        for w in wins:
            starts[w["start"]] = starts.get(w["start"], 0) + 1
        touching = sum(starts.get(w["finish"], 0) for w in wins)
        if touching < 2:
            out.append(f"only {touching} touching pair(s) of windows, at least 2 are needed")
    # alarms: on tiers M, L (and X, which uses the L ranges) 1.2 <= count / (last tick + 1) <= 1.8
    # and at least 6 distinct priorities including 1
    alarms = D.table("incidents", cid)
    if alarms and c["tier"] != "S":
        count, ticks = len(alarms), alarms[-1]["tick"] + 1
        if not (6 * ticks <= 5 * count and 5 * count <= 9 * ticks):
            out.append(f"alarms per tick is {count}/{ticks} = {count / ticks:.2f}, it must be 1.2 to 1.8")
        prios = {a["priority"] for a in alarms}
        if len(prios) < 6 or 1 not in prios:
            out.append(f"alarms use {len(prios)} distinct priorities (1 present: {1 in prios}), "
                       f"at least 6 including 1 are needed")
    # drum prices must not all be proportional to length: price(j) = j * price(1) for every j
    drum = sorted(D.table("drum_prices", cid), key=lambda r: r["length"])
    if drum and all(r["price"] == r["length"] * drum[0]["price"] for r in drum):
        out.append("the drum prices are all proportional to length")


CHECKS.append(("V2b", check_v2b))

# ===== V7a: signature rules, studies 1 to 3 =====
def _share(rows, key, values):
    """Exact fraction of rows whose key is in values."""
    return Fraction(sum(1 for r in rows if r[key] in values), len(rows)) if rows else Fraction(0)


def _degree(cid, D):
    """Average degree 2E / V as an exact fraction."""
    return Fraction(2 * len(D.table("roads", cid)), max(1, len(D.table("locations", cid))))


def _wave_count(cid, D):
    return len({w["wave_no"] for w in D.table("waves", cid)})


def _log_text(cid, D):
    parts = sorted(D.table("radio_log", cid), key=lambda r: r["part"])
    return "".join(r["text"] for r in parts if isinstance(r["text"], str))


def _alarm_facts(cid, D):
    """(number of alarms, number of ticks = last tick + 1, mean priority as a fraction)."""
    alarms = D.table("incidents", cid)
    if not alarms:
        return 0, 1, Fraction(0)
    return len(alarms), alarms[-1]["tick"] + 1, Fraction(sum(a["priority"] for a in alarms), len(alarms))


def _window_overlaps_per_window(cid, D):
    """Average number of other windows that each window overlaps (touching does not count).
    Overlapping pairs = all pairs - pairs that are apart; a pair is apart when one window
    finishes at or before the other starts, which is counted once with a sorted list."""
    from bisect import bisect_right
    wins = D.table("windows", cid)
    n = len(wins)
    if n == 0:
        return Fraction(0)
    finishes = sorted(w["finish"] for w in wins)
    apart = sum(bisect_right(finishes, w["start"]) for w in wins)
    pairs = n * (n - 1) // 2 - apart
    return Fraction(2 * pairs, n)


def check_v7a(cid, D, c, out):
    """V7: signature rules of case studies 1 to 3 (cases 0 to 45; traps waive them)."""
    k, study = c["case_no"], c["scenario"]
    if k >= 46 or study not in (1, 2, 3):
        return
    crates, locs = D.table("crates", cid), D.table("locations", cid)
    deg, waves = _degree(cid, D), _wave_count(cid, D)
    if study == 1:                                       # Delta Flood
        if not Fraction(22, 10) <= deg <= Fraction(32, 10):
            out.append(f"study 1: average degree {float(deg):.2f} must be 2.2 to 3.2")
        penalised = Fraction(sum(1 for l in locs if l["penalty"] >= 2), len(locs))
        if penalised < Fraction(40, 100):
            out.append(f"study 1: only {float(penalised):.0%} of locations have penalty 2 or more, need 40%")
        if waves < 3:
            out.append(f"study 1: {waves} waves, at least 3 are needed")
        if _share(crates, "cat", (0, 1)) < Fraction(55, 100):
            out.append(f"study 1: food and water crates are {float(_share(crates, 'cat', (0, 1))):.0%}, need 55%")
    if study == 2:                                       # Mountain Earthquake
        if not Fraction(20, 10) <= deg <= Fraction(26, 10):
            out.append(f"study 2: average degree {float(deg):.2f} must be 2.0 to 2.6")
        if _share(crates, "cat", (2, 3)) < Fraction(45, 100):
            out.append(f"study 2: medicine and tool crates are {float(_share(crates, 'cat', (2, 3))):.0%}, need 45%")
        mean = _alarm_facts(cid, D)[2]
        if mean < 6:
            out.append(f"study 2: mean alarm priority {float(mean):.2f} must be at least 6.0")
    if study == 3:                                       # Coastal Cyclone
        shelters = Fraction(sum(1 for l in locs if l["type"] == "S"), len(locs))
        if shelters < Fraction(25, 100):
            out.append(f"study 3: only {float(shelters):.0%} of locations are shelters, need 25%")
        if waves < 3:
            out.append(f"study 3: {waves} waves, at least 3 are needed")
        overlaps = _window_overlaps_per_window(cid, D)
        if overlaps < 2:
            out.append(f"study 3: each window overlaps {float(overlaps):.2f} others on average, need 2")
        symbols = len(set(_log_text(cid, D)))
        if symbols < 30:
            out.append(f"study 3: the log uses {symbols} of the 38 symbols, at least 30 are needed")


CHECKS.append(("V7a", check_v7a))

# ===== V7b: signature rules, studies 4 to 6 =====
def check_v7b(cid, D, c, out):
    """V7: signature rules of case studies 4 to 6 (cases 0 to 45; traps waive them)."""
    k, study = c["case_no"], c["scenario"]
    if k >= 46 or study not in (4, 5, 6):
        return
    crates, locs, roads = D.table("crates", cid), D.table("locations", cid), D.table("roads", cid)
    V = len(locs)
    deg = _degree(cid, D)
    if study == 4:                                       # Urban Flash Flood
        if deg < Fraction(35, 10):
            out.append(f"study 4: average degree {float(deg):.2f} must be at least 3.5")
        if c["tier"] in ("M", "L"):
            count, ticks, _ = _alarm_facts(cid, D)
            if 2 * count < 3 * ticks:                    # count / ticks >= 1.5
                out.append(f"study 4: {count} alarms in {ticks} ticks is {count / ticks:.2f} per tick, need 1.5")
        if _share(crates, "cat", (4,)) < Fraction(10, 100):
            out.append(f"study 4: rare crates are {float(_share(crates, 'cat', (4,))):.0%}, need 10%")
    if study == 5:                                       # Landslide Corridor
        if deg > Fraction(24, 10):
            out.append(f"study 5: average degree {float(deg):.2f} must be at most 2.4")
        roads_at = {}
        for r in roads:
            for end in (r["u"], r["v"]):
                roads_at[end] = roads_at.get(end, 0) + 1
        busiest = max(roads_at.values()) if roads_at else 0
        if busiest > 4:
            out.append(f"study 5: a location has {busiest} roads, at most 4 are allowed")
        edges = graph_edges(roads, V)
        hops = bfs_hops(V, edges)
        far = max((h for h in hops if h is not None), default=0)
        if far < V // 4:
            out.append(f"study 5: the farthest location is {far} roads from the HQ, need at least {V // 4}")
        waves = _wave_count(cid, D)
        if waves < 3:
            out.append(f"study 5: {waves} waves, at least 3 are needed")
        closed = {w["road_no"] for w in D.table("waves", cid)}
        open_edges = [(r["u"], r["v"], r["minutes"]) for r in roads
                      if r["road_no"] not in closed and isinstance(r["u"], int) and isinstance(r["v"], int)
                      and 0 <= r["u"] < V and 0 <= r["v"] < V]
        after = bfs_hops(V, open_edges)
        targets = [c["target_0"], c["target_1"], c["target_2"]]
        if not any(t in range(V) and after[t] is None for t in targets):
            out.append("study 5: with every wave closed, all three targets can still be reached from the HQ")
    if study == 6:                                       # Outbreak Camp
        if _share(crates, "cat", (1, 2)) < Fraction(55, 100):
            out.append(f"study 6: medicine and water crates are {float(_share(crates, 'cat', (1, 2))):.0%}, need 55%")
        early = sum(1 for r in crates if r["expiry"] <= 300)
        if 2 * early < len(crates):
            out.append(f"study 6: only {early} of {len(crates)} crates expire by hour 300, need half")
        text = _log_text(cid, D)
        top = max((text.count(ch) for ch in set(text)), default=0)
        if 4 * top < len(text):
            out.append(f"study 6: the most common log symbol is {top / len(text):.0%} of the log, need 25%")


CHECKS.append(("V7b", check_v7b))

# ===== VARIETY: cross-case rules =====
VARIETY_INFO = []                      # lines for the report, filled by check_variety


def check_variety(D):
    """The four variety rules of Section 3. Returns a list of problems and fills VARIETY_INFO."""
    problems, VARIETY_INFO[:] = [], []
    ids = D.case_ids()
    cases = {cid: D.table("cases", cid)[0] for cid in ids if D.table("cases", cid)}
    tier_s = [cid for cid in ids if cid in cases and cases[cid]["tier"] == "S"]

    # 1. value-per-kg greedy is not optimal in at least 5 tier S cases
    greedy_fails = 0
    for cid in tier_s:
        crates = D.table("crates", cid)
        left, got = cases[cid]["capacity"], 0
        for r in sorted(crates, key=lambda r: (-Fraction(r["value"], r["weight"]), r["crate_id"])):
            if r["weight"] <= left:
                left -= r["weight"]
                got += r["value"]
        best = knapsack_best([r["weight"] for r in crates], [r["value"] for r in crates], cases[cid]["capacity"])
        greedy_fails += got < best
    VARIETY_INFO.append(f"variety 1: greedy by value per kg is not optimal in {greedy_fails} tier S cases (need 5)")
    if greedy_fails < 5:
        problems.append(f"variety 1: greedy is beaten in only {greedy_fails} tier S cases, need 5")

    # 2. in at least 5 tier S cases, for some target every fewest-roads route costs more than a cheapest route
    costly = 0
    for cid in tier_s:
        locs, roads = D.table("locations", cid), D.table("roads", cid)
        V = len(locs)
        penalties = [l["penalty"] for l in sorted(locs, key=lambda l: l["loc_id"])]
        _, cheap, fewest = route_costs(V, graph_edges(roads, V), penalties)
        targets = [cases[cid]["target_0"], cases[cid]["target_1"], cases[cid]["target_2"]]
        costly += any(fewest[t] > cheap[t] for t in targets)
    VARIETY_INFO.append(f"variety 2: fewest-roads routes cost more than a cheapest route in {costly} tier S cases (need 5)")
    if costly < 5:
        problems.append(f"variety 2: only {costly} tier S cases have a costlier fewest-roads route, need 5")

    # 3. safety rules per switch over the 26 cases of tiers M and L
    ratios = []
    for cid in ids:
        if cid in cases and cases[cid]["tier"] in ("M", "L"):
            rules, nv = len(D.table("safety_rules", cid)), cases[cid]["safety_vars"]
            ratios.append(Fraction(rules, nv))
    low = sum(1 for r in ratios if r < Fraction(35, 10))
    mid = sum(1 for r in ratios if Fraction(35, 10) <= r <= Fraction(48, 10))
    high = sum(1 for r in ratios if r > Fraction(48, 10))
    VARIETY_INFO.append(f"variety 3: {len(ratios)} M and L cases, rules per switch below 3.5: {low} (need 5), "
                        f"3.5 to 4.8: {mid} (need 8), above 4.8: {high} (need 5)")
    if len(ratios) != 26:
        problems.append(f"variety 3: expected 26 cases of tiers M and L, found {len(ratios)}")
    if ratios and (min(ratios) < Fraction(25, 10) or max(ratios) > 6):
        problems.append("variety 3: a rules-per-switch ratio is outside 2.5 to 6.0")
    if low < 5 or mid < 8 or high < 5:
        problems.append(f"variety 3: bands are {low} / {mid} / {high}, need at least 5 / 8 / 5")

    # 4. no two cases equal in any module of 8 or more rows (a module = one sheet for one case)
    equal = 0
    for sheet in SHEETS:
        if sheet == "cases":
            continue
        seen = {}
        for cid, rows in D.by_case.get(sheet, {}).items():
            if cid is None or len(rows) < 8:
                continue
            key = tuple(tuple(r[1:]) for r in rows)
            if key in seen:
                equal += 1
                problems.append(f"variety 4: sheet {sheet}: cases {seen[key]} and {cid} are equal")
            else:
                seen[key] = cid
    VARIETY_INFO.append(f"variety 4: {equal} pairs of equal modules of size 8 or more (need 0)")
    return problems

def check_variety(D):
    """Placeholder until the variety commit: returns no problems."""
    return []
SHOW = 8                                  # lines shown per rule for one case


def validate_case(cid, D):
    cases = D.table("cases", cid)
    if len(cases) != 1:
        return [f"V1: sheet cases has {len(cases)} rows for this case_id"]
    c = cases[0]
    problems = []
    for rule, check in CHECKS:
        out = []
        try:
            check(cid, D, c, out)
        except Exception as e:           # a broken file must be reported, not crash the validator
            out.append(f"could not run this check ({type(e).__name__}: {e})")
        problems += [f"{rule}: {x}" for x in out[:SHOW]]
        if len(out) > SHOW:
            problems.append(f"{rule}: ... and {len(out) - SHOW} more")
    return problems


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else "cases.xlsx"
    D = Data(path)
    print(f"Validating {path}" + (" (--allow-partial)" if ALLOW_PARTIAL else ""))
    workbook_problems = check_workbook(D)
    if not ALLOW_PARTIAL:                       # the variety rules need all 50 cases
        workbook_problems += ["V7: " + p for p in check_variety(D)]
    for line in VARIETY_INFO:
        print(line)
    for p in workbook_problems:
        print("WORKBOOK:", p)
    failed = 0
    for cid in D.case_ids():
        problems = validate_case(cid, D)
        print(f"{cid}: {'PASS' if not problems else 'FAIL'}")
        for p in problems:
            print("    " + p)
        failed += bool(problems)
    total = len(D.case_ids())
    ok = not failed and not workbook_problems
    print(f"\nRESULT: {total - failed} of {total} cases pass"
          + ("" if not workbook_problems else f", {len(workbook_problems)} workbook problem(s)"))
    print(f"Checks run: {', '.join(r for r, _ in CHECKS)}"
          + ("" if ALLOW_PARTIAL else ", variety") + ".")
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()