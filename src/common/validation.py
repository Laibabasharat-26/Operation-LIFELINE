"""Validation layer: input checks and small output checks. They return error lists, never raise."""
from src.common.sorting import ordered


FATAL_PREFIXES = ("duplicate", "malformed")


def split_problems(errors):
    """(fatal, warnings). Fatal problems make any answer meaningless; warnings are range
    problems that the modules already cope with (they skip the offending row)."""
    fatal = [e for e in errors if e.startswith(FATAL_PREFIXES)]
    return fatal, [e for e in errors if not e.startswith(FATAL_PREFIXES)]


def check_case(case):
    """Input check for one case (dict from loader.get_case). Returns a list of error strings and
    never raises: a row with a missing or wrongly typed field becomes a 'malformed' error."""
    errors = []
    try:
        ids = [l["loc_id"] for l in case["locations"]]
        if len(ids) != len(set(ids)):
            errors.append("duplicate loc_id")
        idset = set(ids)
        road_nos = [r["road_no"] for r in case["roads"]]
        if len(road_nos) != len(set(road_nos)):
            errors.append("duplicate road_no")
        for r in case["roads"]:
            if r["u"] not in idset or r["v"] not in idset:
                errors.append("road %s points to a missing location" % r["road_no"])
            if r["minutes"] is None or r["minutes"] <= 0:
                errors.append("road %s has non-positive minutes" % r["road_no"])
        crate_ids = [c["crate_id"] for c in case["crates"]]
        if len(crate_ids) != len(set(crate_ids)):
            errors.append("duplicate crate_id")
        for c in case["crates"]:
            if c["weight"] is None or c["weight"] <= 0:
                errors.append("crate %s has non-positive weight" % c["crate_id"])
        for w in case["windows"]:
            if w["finish"] < w["start"]:
                errors.append("window %s finishes before it starts" % w["window_id"])
    except (KeyError, TypeError, AttributeError) as e:
        errors.append("malformed data (%s: %s)" % (type(e).__name__, e))
    return errors


def is_prefix_free(codes):
    """codes: dict symbol -> bit string."""
    words = ordered(codes.values())
    for i in range(len(words) - 1):
        if words[i + 1].startswith(words[i]):
            return False
    return True


def is_permutation(tour, n):
    return ordered(tour) == list(range(n))


def tour_length(tour, sites):
    """Closed tour, Manhattan distance. sites: dict site_no -> (x, y)."""
    total = 0
    for i in range(len(tour)):
        a = sites[tour[i]]
        b = sites[tour[(i + 1) % len(tour)]]
        total += abs(a[0] - b[0]) + abs(a[1] - b[1])
    return total


def route_uses_open_roads(route, adjacency):
    """adjacency: dict u -> list of (v, cost, road_no). route: list of locations."""
    for i in range(len(route) - 1):
        if not any(v == route[i + 1] for v, _, _ in adjacency.get(route[i], [])):
            return False
    return True
