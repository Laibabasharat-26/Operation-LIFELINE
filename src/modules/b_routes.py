"""Module B: route planning.
Step cost of u -> v is minutes(u,v) + penalty[v] (the penalty belongs to the destination).
Primary: Dijkstra with our own heap for the cheapest route; BFS for reachability and the
fewest-roads route (level by level, neighbours in ascending id).
Baseline: Bellman-Ford.
Tie rule for the cheapest route: heap key (cost, location); a parent changes only on a strictly
smaller cost, so the first route found wins."""
from src.common.counters import count
from src.common.min_heap import MinHeap
from src.common.sorting import merge_sort, ordered

INF = float("inf")


def build_adjacency(locations, roads, blocked=None, minutes_fn=None, penalty_fn=None):
    """adjacency[u] = list of (v, cost, road_no), sorted by v. Closed roads are left out."""
    blocked = blocked or set()
    penalty = {l["loc_id"]: l["penalty"] for l in locations}
    if penalty_fn:
        penalty = {k: penalty_fn(p) for k, p in penalty.items()}
    adj = {l["loc_id"]: [] for l in locations}
    for r in roads:
        if r["road_no"] in blocked or r["u"] not in adj or r["v"] not in adj:
            continue                                   # closed road, or a road to nowhere: ignored
        m = minutes_fn(r["minutes"]) if minutes_fn else r["minutes"]
        adj[r["u"]].append((r["v"], m + penalty[r["v"]], r["road_no"]))
        adj[r["v"]].append((r["u"], m + penalty[r["u"]], r["road_no"]))
    for u in adj:
        adj[u] = merge_sort(adj[u], key=lambda t: (t[0], t[1]))
    return adj


def bfs(adj, source, ops=None):
    """Returns (parent, level) of every reachable location. Fewest-roads routes come from parent."""
    parent = {source: None}
    level = {source: 0}
    queue = [source]
    head = 0
    count(ops, "queue_ops")
    while head < len(queue):
        u = queue[head]
        head += 1
        count(ops, "queue_ops")
        count(ops, "nodes_visited")
        for v, _, _ in adj[u]:
            count(ops, "edges_examined")
            if v not in parent:
                parent[v] = u
                level[v] = level[u] + 1
                queue.append(v)
                count(ops, "queue_ops")
    return parent, level


def path_from(parent, target):
    path = []
    while target is not None:
        path.append(target)
        target = parent[target]
    path.reverse()
    return path


def route_cost(adj, route):
    total = 0
    for i in range(len(route) - 1):
        total += min(c for v, c, _ in adj[route[i]] if v == route[i + 1])
    return total


def dijkstra(adj, source, ops=None):
    dist = {source: 0}
    parent = {source: None}
    heap = MinHeap(ops)
    heap.push((0, source))
    done = set()
    while len(heap):
        d, u = heap.pop()
        if u in done:
            continue
        done.add(u)
        count(ops, "nodes_visited")
        for v, cost, _ in adj[u]:
            count(ops, "edges_examined")
            nd = d + cost
            if nd < dist.get(v, INF):
                dist[v] = nd
                parent[v] = u
                count(ops, "relaxations")
                heap.push((nd, v))
    return dist, parent


def bellman_ford(adj, source, ops=None):
    dist = {source: 0}
    parent = {source: None}
    nodes = list(adj.keys())
    for _ in range(len(nodes) - 1):
        changed = False
        for u in nodes:
            if u not in dist:
                continue
            for v, cost, _ in adj[u]:
                count(ops, "edges_examined")
                if dist[u] + cost < dist.get(v, INF):
                    dist[v] = dist[u] + cost
                    parent[v] = u
                    count(ops, "relaxations")
                    changed = True
        if not changed:
            break
    return dist, parent


def solve_primary(part, ops=None):
    """part = {"locations","roads","blocked","source","target", optional minutes_fn, penalty_fn}"""
    adj = build_adjacency(part["locations"], part["roads"], part.get("blocked"),
                          part.get("minutes_fn"), part.get("penalty_fn"))
    src, tgt = part["source"], part["target"]
    parent_b, level = bfs(adj, src, ops)
    reachable = ordered(parent_b.keys())
    if tgt not in parent_b:
        return {"status": "NO_ROUTE", "cost": None, "route": [], "reachable": reachable,
                "fewest_route": [], "fewest_cost": None}
    dist, parent_d = dijkstra(adj, src, ops)
    route = path_from(parent_d, tgt)
    fewest = path_from(parent_b, tgt)
    return {"status": "OK", "cost": dist[tgt], "route": route, "reachable": reachable,
            "fewest_route": fewest, "fewest_cost": route_cost(adj, fewest), "adj": adj}


def solve_baseline(part, ops=None):
    adj = build_adjacency(part["locations"], part["roads"], part.get("blocked"),
                          part.get("minutes_fn"), part.get("penalty_fn"))
    src, tgt = part["source"], part["target"]
    dist, parent = bellman_ford(adj, src, ops)
    if tgt not in dist:
        return {"status": "NO_ROUTE", "cost": None, "route": [], "reachable": ordered(dist)}
    return {"status": "OK", "cost": dist[tgt], "route": path_from(parent, tgt),
            "reachable": ordered(dist), "adj": adj}


def check_invariants(part, result):
    errors = []
    if result["status"] != "OK":
        return errors
    adj = result.get("adj") or build_adjacency(part["locations"], part["roads"], part.get("blocked"),
                                               part.get("minutes_fn"), part.get("penalty_fn"))
    route = result["route"]
    if route[0] != part["source"] or route[-1] != part["target"]:
        errors.append("route does not go from the source to the target")
    for i in range(len(route) - 1):
        if not any(v == route[i + 1] for v, _, _ in adj[route[i]]):
            errors.append("route uses a closed or missing road %s-%s" % (route[i], route[i + 1]))
            return errors
    if route_cost(adj, route) != result["cost"]:
        errors.append("reported cost does not match the route")
    return errors


def run_on_case(case, target_index=0, blocked=None, ops=None, **kw):
    part = {"locations": case["locations"], "roads": case["roads"], "blocked": blocked or set(),
            "source": 0, "target": case["meta"]["target_%d" % target_index]}
    part.update(kw)
    return solve_primary(part, ops)
