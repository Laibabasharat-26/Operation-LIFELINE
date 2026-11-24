"""Module C: rescue scheduling (interval scheduling).
Primary: greedy by earliest finish for the COUNT, weighted DP with binary search for the VALUE.
Baselines: brute force (tier S), and greedy-by-value (the rule of thumb for value).
Windows that only touch (finish == start) are compatible. Ties: finish ascending, window_id ascending."""
from src.common.counters import count
from src.common.sorting import merge_sort, ordered


def _by_finish(windows, ops=None):
    return merge_sort(windows, key=lambda w: (w["finish"], w["window_id"]), ops=ops)


def greedy_count(windows, unavailable=None, ops=None):
    unavailable = unavailable or set()
    usable = [w for w in windows if w["window_id"] not in unavailable]
    chosen, last, value = [], None, 0
    for w in _by_finish(usable, ops):
        count(ops, "items_examined")
        if last is None or w["start"] >= last:       # touching is allowed
            chosen.append(w["window_id"])
            value += w["value"]
            last = w["finish"]
    return {"status": "OK", "chosen": chosen, "count": len(chosen), "value": value}


def weighted_dp(windows, unavailable=None, ops=None):
    unavailable = unavailable or set()
    usable = [w for w in windows if w["window_id"] not in unavailable]
    order = _by_finish(usable, ops)
    n = len(order)
    finishes = [w["finish"] for w in order]
    p = [_last_compatible_before(finishes, i, order[i]["start"], ops) for i in range(n)]
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        take = order[i - 1]["value"] + dp[p[i - 1]]
        count(ops, "table_cells")
        dp[i] = take if take > dp[i - 1] else dp[i - 1]      # on a tie we skip the window
    chosen = []
    i = n
    while i > 0:
        take = order[i - 1]["value"] + dp[p[i - 1]]
        if take > dp[i - 1]:
            chosen.append(order[i - 1]["window_id"])
            i = p[i - 1]
        else:
            i -= 1
    chosen.reverse()
    return {"status": "OK", "chosen": chosen, "count": len(chosen), "value": dp[n]}


def _last_compatible_before(finishes, i, start, ops):
    """Among the first i windows (finish order) count those with finish <= start."""
    lo, hi = 0, i
    while lo < hi:
        mid = (lo + hi) // 2
        count(ops, "items_examined")
        if finishes[mid] <= start:
            lo = mid + 1
        else:
            hi = mid
    return lo


def greedy_by_value(windows, unavailable=None, ops=None):
    """Rule of thumb: take the most valuable window that does not clash (value desc, window_id asc)."""
    unavailable = unavailable or set()
    usable = [w for w in windows if w["window_id"] not in unavailable]
    order = merge_sort(usable, key=lambda w: (-w["value"], w["window_id"]), ops=ops)
    taken = []
    for w in order:
        count(ops, "items_examined")
        ok = True
        for t in taken:
            count(ops, "items_examined")
            if w["start"] < t["finish"] and t["start"] < w["finish"]:
                ok = False
                break
        if ok:
            taken.append(w)
    return {"status": "OK", "chosen": ordered(t["window_id"] for t in taken), "count": len(taken),
            "value": sum(t["value"] for t in taken)}


def brute_force(windows, unavailable=None, ops=None, limit=22):
    unavailable = unavailable or set()
    usable = [w for w in windows if w["window_id"] not in unavailable]
    if len(usable) > limit:
        return {"status": "TOO_BIG"}
    best = {"count": 0, "value": 0}

    def rec(i, taken):
        count(ops, "subsets_evaluated")
        if i == len(usable):
            c = len(taken)
            v = sum(t["value"] for t in taken)
            if c > best["count"]:
                best["count"] = c
            if v > best["value"]:
                best["value"] = v
            return
        rec(i + 1, taken)
        w = usable[i]
        if all(w["start"] >= t["finish"] or t["start"] >= w["finish"] for t in taken):
            taken.append(w)
            rec(i + 1, taken)
            taken.pop()

    rec(0, [])
    return {"status": "OK", "count": best["count"], "value": best["value"]}


def solve_primary(part, ops=None):
    unavailable = part.get("unavailable")
    g = greedy_count(part["windows"], unavailable, ops)
    d = weighted_dp(part["windows"], unavailable, ops)
    return {"status": "OK", "count_set": g["chosen"], "count": g["count"], "count_value": g["value"],
            "value_set": d["chosen"], "value": d["value"], "value_count": d["count"]}


def solve_baseline(part, ops=None):
    g = greedy_by_value(part["windows"], part.get("unavailable"), ops)
    return {"status": "OK", "value_set": g["chosen"], "value": g["value"], "count": g["count"],
            "count_value": g["value"], "value_count": g["count"]}


def check_invariants(part, result):
    errors = []
    by_id = {w["window_id"]: w for w in part["windows"]}
    unavailable = part.get("unavailable") or set()
    for key in ("count_set", "value_set"):
        chosen = ordered((by_id[i] for i in result.get(key, [])), key=lambda w: (w["start"], w["finish"]))
        for i in result.get(key, []):
            if i in unavailable:
                errors.append("window %s is unavailable" % i)
        for a, b in zip(chosen, chosen[1:]):
            if b["start"] < a["finish"]:
                errors.append("%s: windows %s and %s overlap" % (key, a["window_id"], b["window_id"]))
    return errors


def run_on_case(case, unavailable=None, ops=None):
    return solve_primary({"windows": case["windows"], "unavailable": unavailable}, ops)
