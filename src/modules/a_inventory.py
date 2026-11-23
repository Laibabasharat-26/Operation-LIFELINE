"""Module A: relief inventory (0/1 knapsack).
Primary: dynamic programming O(nW).  Baseline: greedy by value/weight (exact fraction compare).
Tie rule for greedy: ratio descending, then crate_id ascending."""
from src.common.counters import count
from src.common.sorting import merge_sort, ordered


def _is_count(x):
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def _usable_crates(crates):
    """Drop malformed crates (missing or negative weight/value) instead of crashing."""
    return [c for c in crates if _is_count(c.get("weight")) and _is_count(c.get("value"))]


def solve_primary(part, ops=None):
    """part = {"crates": [...], "capacity": W}. Returns the best load."""
    W = part["capacity"]
    if not _is_count(W):
        return {"status": "INVALID", "chosen": [], "value": 0, "weight": 0}
    crates = _usable_crates(part["crates"])
    items = [c for c in crates if c["weight"] <= W]          # heavier than the truck: never fits
    n = len(items)
    best = [0] * (W + 1)                                      # best[w] = best value with capacity w
    keep = []                                                 # keep[i][w] = 1 if item i taken at w
    for it in items:
        wt, val = it["weight"], it["value"]
        row = bytearray(W + 1)
        for w in range(W, wt - 1, -1):
            cand = best[w - wt] + val
            if cand > best[w]:
                best[w] = cand
                row[w] = 1
        keep.append(row)
        count(ops, "items_examined")
        count(ops, "table_cells", W - wt + 1)
    chosen = []
    total_w = 0
    w = W
    for i in range(n - 1, -1, -1):                            # walk back
        if keep[i][w]:
            chosen.append(items[i]["crate_id"])
            total_w += items[i]["weight"]
            w -= items[i]["weight"]
    chosen = ordered(chosen)
    return {"status": "OK" if items else "NOTHING_FITS", "chosen": chosen,
            "value": best[W], "weight": total_w}


def _ratio_first(a, b):
    """True if crate a comes before b: value/weight descending, exact, then crate_id."""
    left = a["value"] * b["weight"]
    right = b["value"] * a["weight"]
    if left != right:
        return left > right
    return a["crate_id"] < b["crate_id"]


def solve_baseline(part, ops=None):
    """Greedy by ratio: take a crate if it still fits, otherwise skip it and go on."""
    W = part["capacity"]
    if not _is_count(W):
        return {"status": "INVALID", "chosen": [], "value": 0, "weight": 0}
    order = merge_sort(_usable_crates(part["crates"]), less=_ratio_first, ops=ops)
    chosen, weight, value = [], 0, 0
    for c in order:
        count(ops, "items_examined")
        if weight + c["weight"] <= W:
            chosen.append(c["crate_id"])
            weight += c["weight"]
            value += c["value"]
    chosen = ordered(chosen)
    return {"status": "OK", "chosen": chosen, "value": value, "weight": weight}


def brute_force(part, ops=None, limit=22):
    """Exhaustive search for tier S (used only as a check)."""
    crates = part["crates"]
    if len(crates) > limit:
        return {"status": "TOO_BIG"}
    best = [0, []]

    def rec(i, weight, value, taken):
        count(ops, "subsets_evaluated")
        if weight > part["capacity"]:
            return
        if value > best[0]:
            best[0], best[1] = value, list(taken)
        if i == len(crates):
            return
        rec(i + 1, weight, value, taken)
        taken.append(crates[i]["crate_id"])
        rec(i + 1, weight + crates[i]["weight"], value + crates[i]["value"], taken)
        taken.pop()

    rec(0, 0, 0, [])
    return {"status": "OK", "value": best[0], "chosen": ordered(best[1])}


def check_invariants(part, result):
    errors = []
    ids = {c["crate_id"]: c for c in part["crates"]}
    chosen = result.get("chosen", [])
    if len(chosen) != len(set(chosen)):
        errors.append("a crate is loaded twice")
    for cid in chosen:
        if cid not in ids:
            errors.append("unknown crate %s" % cid)
    if not errors:
        weight = sum(ids[c]["weight"] for c in chosen)
        value = sum(ids[c]["value"] for c in chosen)
        if weight > part["capacity"]:
            errors.append("load %d is over the capacity %d" % (weight, part["capacity"]))
        if value != result.get("value"):
            errors.append("reported value does not match the crates")
    return errors


def run_on_case(case, ops=None, values=None):
    """values: optional dict crate_id -> value of the day (campaign)."""
    crates = [dict(c) for c in case["crates"]]
    if values is not None:
        for c in crates:
            c["value"] = values[c["crate_id"]]
    return solve_primary({"crates": crates, "capacity": case["meta"]["capacity"]}, ops)
