"""Module F: network planning (cable). Cheapest set of roads linking every reachable location.
Primary: Kruskal (own merge sort + union-find). Baseline: Prim with our own heap.
Reachable = reachable from the HQ (location 0) over roads that are not closed.
Ties: cable ascending, road_no ascending."""
from src.common.counters import count
from src.common.min_heap import MinHeap
from src.common.sorting import merge_sort, ordered
from src.common.union_find import UnionFind


def _adjacency(locations, roads, blocked):
    adj = {l["loc_id"]: [] for l in locations}
    for r in roads:
        if r["road_no"] in blocked or r["u"] not in adj or r["v"] not in adj:
            continue                                   # closed road, or a road to nowhere: ignored
        adj[r["u"]].append(r["v"])
        adj[r["v"]].append(r["u"])
    return adj


def _components(adj):
    """Number of connected components of the open-road graph."""
    seen, comps = set(), 0
    for s in adj:
        if s in seen:
            continue
        comps += 1
        seen.add(s)
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return comps


def _reachable(locations, roads, blocked, source=0):
    adj = _adjacency(locations, roads, blocked)
    if source not in adj:
        return set()                                   # no HQ in this data: nothing is reachable
    seen = {source}
    stack = [source]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def _no_hq():
    return {"status": "NO_HQ", "chosen": [], "total_cable": 0, "reachable": 0, "components_skipped": 0}


def _result(part, blocked, chosen, total, reach):
    comps = _components(_adjacency(part["locations"], part["roads"], blocked))
    return {"status": "OK", "chosen": ordered(chosen), "total_cable": total, "reachable": len(reach),
            "components_skipped": comps - 1}


def solve_primary(part, ops=None):
    blocked = part.get("blocked") or set()
    reach = _reachable(part["locations"], part["roads"], blocked)
    if not reach:
        return _no_hq()
    edges = [r for r in part["roads"] if r["road_no"] not in blocked and r["u"] in reach and r["v"] in reach]
    by_cable = merge_sort(edges, key=lambda r: (r["cable"], r["road_no"]), ops=ops)
    ids = {loc: i for i, loc in enumerate(ordered(reach))}
    uf = UnionFind(len(ids), ops)
    chosen, total = [], 0
    for r in by_cable:
        count(ops, "edges_examined")
        if uf.union(ids[r["u"]], ids[r["v"]]):
            chosen.append(r["road_no"])
            total += r["cable"]
    return _result(part, blocked, chosen, total, reach)


def solve_baseline(part, ops=None):
    blocked = part.get("blocked") or set()
    reach = _reachable(part["locations"], part["roads"], blocked)
    if not reach:
        return _no_hq()
    adj = {loc: [] for loc in reach}
    for r in part["roads"]:
        if r["road_no"] not in blocked and r["u"] in reach and r["v"] in reach:
            adj[r["u"]].append((r["cable"], r["road_no"], r["v"]))
            adj[r["v"]].append((r["cable"], r["road_no"], r["u"]))
    start = 0
    visited = {start}
    heap = MinHeap(ops)
    for e in adj[start]:
        heap.push(e)
    chosen, total = [], 0
    while len(heap) and len(visited) < len(reach):
        cable, road_no, v = heap.pop()
        count(ops, "edges_examined")
        if v in visited:
            continue
        visited.add(v)
        chosen.append(road_no)
        total += cable
        for e in adj[v]:
            if e[2] not in visited:
                heap.push(e)
    return _result(part, blocked, chosen, total, reach)


def check_invariants(part, result):
    errors = []
    blocked = part.get("blocked") or set()
    by_no = {r["road_no"]: r for r in part["roads"]}
    reach = _reachable(part["locations"], part["roads"], blocked)
    if not reach:
        return [] if result.get("status") == "NO_HQ" else ["no HQ in the data but a network was returned"]
    if len(result["chosen"]) != len(reach) - 1:
        errors.append("a spanning tree of %d locations needs %d roads" % (len(reach), len(reach) - 1))
    ids = {loc: i for i, loc in enumerate(ordered(reach))}
    uf = UnionFind(len(ids))
    total = 0
    for no in result["chosen"]:
        r = by_no[no]
        if no in blocked:
            errors.append("road %s is closed" % no)
            continue
        if not uf.union(ids[r["u"]], ids[r["v"]]):
            errors.append("road %s makes a cycle" % no)
        total += r["cable"]
    if not errors and total != result["total_cable"]:
        errors.append("reported cable does not match the roads")
    return errors


def run_on_case(case, blocked=None, ops=None):
    return solve_primary({"locations": case["locations"], "roads": case["roads"],
                          "blocked": blocked or set()}, ops)
