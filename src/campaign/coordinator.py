"""Campaign coordinator: plays the seven days on one case using modules A, B, C and D.
Each day starts from the base case (changes are per day; closures on days 6 and 7 are all waves).
Baseline run: Bellman-Ford route, greedy load, greedy-by-value windows, linear-scan queue.

The input is checked with the validation layer first. A case that fails the check is reported
as INVALID_INPUT for every day and no module is run on it."""
from src.common.loader import roads_in_waves, all_wave_roads
from src.common.validation import check_case, split_problems
from src.campaign.calendar import DAYS
from src.modules import a_inventory as A, b_routes as B, c_scheduling as C, d_queue as D


def _blocked(case, day):
    w = day["wave"]
    if w is None:
        return set()
    if w == "ALL":
        return all_wave_roads(case)
    return roads_in_waves(case, [w])


def road_minutes_fn(day):
    """Storm: road minutes x 1.5, rounded up. ceil(1.5 * m) = (3m + 1) // 2 for whole minutes."""
    return (lambda m: (3 * m + 1) // 2) if day["minutes_x1_5"] else None


def penalty_fn(day):
    """Dangerous area: every penalty of 2 or more is doubled."""
    pen_from = day["penalty_double_from"]
    return (lambda p: p * 2 if p >= pen_from else p) if pen_from is not None else None


def day_crates(case, day):
    """Crate list with the day's value multipliers applied (integers, so floor is exact)."""
    return [dict(c, value=c["value"] * day["value_mult"].get(c["cat"], 1)) for c in case["crates"]]


def day_alarms(case, day):
    """Base alarms plus the extra alarms of the day (priority from the calendar, tick 0)."""
    alarms = [dict(a) for a in case["incidents"]]
    next_id = max([a["alarm_id"] for a in alarms] + [0]) + 1
    for pr in day["extra_alarms"]:
        alarms.append({"alarm_id": next_id, "tick": 0, "priority": pr})
        next_id += 1
    return alarms


def unavailable_windows(case, day):
    """A window is unavailable on a day if (window_id + day) % 5 == 0."""
    return {w["window_id"] for w in case["windows"] if (w["window_id"] + day["day"]) % 5 == 0}


def _check(rec, label, errors):
    """Record a constraint check with its outcome, so the CLI can show what was verified."""
    rec["checks"].append("%s: %s" % (label, "ok" if not errors else "FAILED"))
    rec["errors"] += errors


def _invalid_record(day, problems):
    return {"day": day["day"], "event": day["event"], "checks": ["input validation: FAILED"],
            "errors": ["input: " + p for p in problems[:5]], "blocked_roads": 0, "target": -1,
            "route_status": "INVALID_INPUT", "route_cost": None, "route_stops": 0, "route": [],
            "reachable": 0, "load_value": None, "load_weight": None, "loaded": [],
            "windows_count": 0, "windows_count_value": 0, "windows_value": 0, "windows_value_count": 0,
            "windows_unavailable": 0, "alarms": 0, "max_backlog": 0, "mean_wait": 0.0, "first_released": []}


def run_day(case, day, use_baseline=False):
    rec = {"day": day["day"], "event": day["event"], "checks": [], "errors": []}
    blocked = _blocked(case, day)
    rec["blocked_roads"] = len(blocked)
    target = case["meta"]["target_%d" % day["target"]]
    rec["target"] = target

    # ---- route (module B) ----
    part = {"locations": case["locations"], "roads": case["roads"], "blocked": blocked,
            "source": 0, "target": target, "minutes_fn": road_minutes_fn(day), "penalty_fn": penalty_fn(day)}
    route = B.solve_baseline(part) if use_baseline else B.solve_primary(part)
    rec["route_status"] = route["status"]
    rec["route_cost"] = route["cost"]
    rec["route"] = list(route["route"])
    rec["route_stops"] = len(route["route"])
    rec["reachable"] = len(route["reachable"])
    _check(rec, "route uses only open roads", B.check_invariants(part, route))
    trip = route["status"] == "OK"
    rec["checks"].append("destination reachable: %s" % ("yes" if trip else "no, trip skipped"))
    if not use_baseline and trip:
        rec["fewest_roads_cost"] = route["fewest_cost"]

    # ---- load (module A) ----
    rec["load_value"] = rec["load_weight"] = None
    rec["loaded"] = []
    if day["loading"] and trip:
        apart = {"crates": day_crates(case, day), "capacity": case["meta"]["capacity"]}
        load = A.solve_baseline(apart) if use_baseline else A.solve_primary(apart)
        rec["load_value"], rec["load_weight"] = load["value"], load["weight"]
        rec["loaded"] = list(load["chosen"])
        _check(rec, "load <= capacity, no crate twice", A.check_invariants(apart, load))
    elif day["loading"]:
        rec["note"] = "trip skipped: target unreachable, nothing loaded"
    else:
        rec["note"] = "no loading on this day (one-way evacuation)"

    # ---- rescue windows (module C) ----
    unavailable = unavailable_windows(case, day)
    cpart = {"windows": case["windows"], "unavailable": unavailable}
    sched = C.solve_baseline(cpart) if use_baseline else C.solve_primary(cpart)
    # two different schedules in the primary run: the largest COUNT and the largest VALUE
    rec["windows_count"] = sched["count"]
    rec["windows_count_value"] = sched["count_value"]
    rec["windows_value"] = sched["value"]
    rec["windows_value_count"] = sched["value_count"]
    rec["windows_unavailable"] = len(unavailable)
    _check(rec, "staffed windows do not overlap, none unavailable", C.check_invariants(cpart, sched))

    # ---- alarms (module D) ----
    alarms = day_alarms(case, day)
    qpart = {"alarms": alarms}
    q = D.solve_baseline(qpart) if use_baseline else D.solve_primary(qpart)
    rec["alarms"] = len(alarms)
    rec["max_backlog"] = q["max_backlog"]
    rec["mean_wait"] = round(q["mean_wait"], 2)
    rec["first_released"] = q["order"][:3]
    _check(rec, "one alarm per tick, urgency order", D.check_invariants(qpart, q))
    return rec


def run_campaign(case, use_baseline=False, days=None):
    """Play the calendar. days = how many days to play (default all seven)."""
    fatal, warnings = split_problems(check_case(case))
    plan = DAYS if days is None else DAYS[:max(0, min(days, len(DAYS)))]
    if fatal:
        records = [_invalid_record(d, fatal) for d in plan]
    else:
        records = [run_day(case, d, use_baseline) for d in plan]
    for r in records:
        r["warnings"] = list(warnings)
    return records


def compare(primary, baseline):
    """Per-day differences between the primary and the baseline run."""
    rows = []
    for p, b in zip(primary, baseline):
        row = {"day": p["day"]}
        for key in ("route_cost", "load_value", "windows_value", "windows_count", "mean_wait"):
            pv, bv = p.get(key), b.get(key)
            row[key] = (pv, bv)
        rows.append(row)
    return rows
