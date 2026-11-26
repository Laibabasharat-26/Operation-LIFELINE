"""Module H: hard planning questions.
Safety rules: DPLL (primary) vs brute force.   Rations: subset-sum DP (primary) vs brute force.
Tour: Held-Karp (exact, 15 sites or fewer) and nearest-neighbour + 2-opt (heuristic, any size).
Cover: branching (exact, with a node budget) vs brute force; greedy cover and a matching lower bound
are reported when the budget runs out.
A literal is a signed switch number: 5 means switch 5 is ON, -5 means switch 5 is OFF."""
import sys

from src.common.counters import count
from src.common.validation import tour_length
from src.common.sorting import ordered


# ---------- safety rules (3-SAT) ----------
def dpll(rules, n_vars, ops=None):
    """rules: list of 3-literal lists. Returns {switch: 0/1} or None."""
    clauses = [list(r) for r in rules]
    if any(not c for c in clauses):
        return None                                   # an empty rule can never be satisfied
    need = 4 * n_vars + 1000                          # branching depth is at most n_vars
    if sys.getrecursionlimit() < need:
        sys.setrecursionlimit(need)
    result = _dpll(clauses, {}, ops)
    if result is None:
        return None
    return {v: result.get(v, 0) for v in range(1, n_vars + 1)}


def _simplify(clauses, lit):
    out = []
    for c in clauses:
        if lit in c:
            continue                      # clause satisfied
        if -lit in c:
            c = [x for x in c if x != -lit]
            if not c:
                return None               # empty clause: conflict
        out.append(c)
    return out


def _dpll(clauses, assign, ops):
    count(ops, "search_nodes")
    assign = dict(assign)
    while True:                                                          # unit and pure rules, no recursion
        unit = next((c[0] for c in clauses if len(c) == 1), None)       # unit propagation
        if unit is not None:
            assign[abs(unit)] = 1 if unit > 0 else 0
            clauses = _simplify(clauses, unit)
            if clauses is None:
                return None
            continue
        if not clauses:
            return assign
        lits = {x for c in clauses for x in c}
        pure = None                                                      # pure literal rule (smallest first)
        for x in lits:
            if -x not in lits and (pure is None or x < pure):
                pure = x
        if pure is None:
            break
        count(ops, "search_nodes")
        assign[abs(pure)] = 1 if pure > 0 else 0
        clauses = _simplify(clauses, pure)
    var = min(abs(x) for x in lits)                                     # branch
    for lit in (var, -var):
        reduced = _simplify(clauses, lit)
        if reduced is None:
            continue
        a = dict(assign)
        a[var] = 1 if lit > 0 else 0
        res = _dpll(reduced, a, ops)
        if res is not None:
            return res
    return None


def sat_brute_force(rules, n_vars, ops=None, limit=20):
    if n_vars > limit:
        return "TOO_BIG"
    for mask in range(1 << n_vars):
        count(ops, "assignments_tried")
        ok = True
        for r in rules:
            if not any(((mask >> (abs(l) - 1)) & 1) == (1 if l > 0 else 0) for l in r):
                ok = False
                break
        if ok:
            return {v: (mask >> (v - 1)) & 1 for v in range(1, n_vars + 1)}
    return None


def rules_satisfied(rules, assignment):
    return all(any(assignment[abs(l)] == (1 if l > 0 else 0) for l in r) for r in rules)


# ---------- rations (subset sum) ----------
def subset_sum_dp(values, target, ops=None):
    """values: list of ints. Returns a list of chosen indices, or None."""
    if target < 0:
        return None
    reach = [bytearray(target + 1)]
    reach[0][0] = 1
    for i, v in enumerate(values):
        prev = reach[-1]
        cur = bytearray(prev)
        for s in range(target, v - 1, -1):
            if prev[s - v] and not cur[s]:
                cur[s] = 1
        count(ops, "table_cells", target + 1)
        reach.append(cur)
    if not reach[-1][target]:
        return None
    chosen, s = [], target
    for i in range(len(values) - 1, -1, -1):
        if reach[i][s]:
            continue                      # reachable without item i
        chosen.append(i)
        s -= values[i]
    chosen.reverse()
    return chosen


def subset_sum_brute(values, target, ops=None, limit=22):
    if len(values) > limit:
        return "TOO_BIG"
    for mask in range(1 << len(values)):
        count(ops, "subsets_evaluated")
        if sum(values[i] for i in range(len(values)) if (mask >> i) & 1) == target:
            return [i for i in range(len(values)) if (mask >> i) & 1]
    return None


# ---------- tour ----------
def _dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def held_karp(sites, ops=None, limit=15):
    """sites: dict site_no -> (x, y), start at the smallest site number. Returns (length, tour)."""
    nodes = ordered(sites)
    n = len(nodes)
    if n > limit:
        return None
    if n <= 2:
        return tour_length(nodes, sites), nodes
    P = [sites[v] for v in nodes]
    INF = float("inf")
    size = 1 << (n - 1)
    dp = [[INF] * (n - 1) for _ in range(size)]      # city 0 is the start; others are 1..n-1
    parent = [[-1] * (n - 1) for _ in range(size)]
    for j in range(n - 1):
        dp[1 << j][j] = _dist(P[0], P[j + 1])
    for mask in range(size):
        for j in range(n - 1):
            if not (mask >> j) & 1 or dp[mask][j] == INF:
                continue
            for k in range(n - 1):
                if (mask >> k) & 1:
                    continue
                count(ops, "states")
                nm = mask | (1 << k)
                cand = dp[mask][j] + _dist(P[j + 1], P[k + 1])
                if cand < dp[nm][k]:
                    dp[nm][k] = cand
                    parent[nm][k] = j
    full = size - 1
    best, last = INF, -1
    for j in range(n - 1):
        cand = dp[full][j] + _dist(P[j + 1], P[0])
        if cand < best:
            best, last = cand, j
    order = []
    mask, j = full, last
    while j != -1:
        order.append(nodes[j + 1])
        pj = parent[mask][j]
        mask ^= 1 << j
        j = pj
    order.append(nodes[0])
    order.reverse()
    return best, order


def tour_heuristic(sites, ops=None):
    """Nearest neighbour from the smallest site number, then 2-opt (only moves that shorten the tour)."""
    nodes = ordered(sites)
    tour = [nodes[0]]
    left = set(nodes[1:])
    while left:
        cur = sites[tour[-1]]
        best = None
        for v in ordered(left):
            count(ops, "distance_checks")
            d = _dist(cur, sites[v])
            if best is None or d < best[0]:
                best = (d, v)
        tour.append(best[1])
        left.discard(best[1])
    improved = True
    n = len(tour)
    while improved and n > 3:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                a, b = sites[tour[i]], sites[tour[i + 1]]
                c, d = sites[tour[j]], sites[tour[(j + 1) % n]]
                count(ops, "distance_checks", 4)
                if _dist(a, c) + _dist(b, d) < _dist(a, b) + _dist(c, d):
                    tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])
                    improved = True
    return tour_length(tour, sites), tour


# ---------- sensor cover ----------
def vertex_cover_branch(edges, k, ops=None, budget=200000):
    """At most k nodes touching every edge. Returns a list, None (impossible) or "BUDGET"."""
    adj = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    state = {"nodes": 0}
    out = _branch(adj, k, [], ops, state, budget)
    return out


def _branch(adj, k, chosen, ops, state, budget):
    state["nodes"] += 1
    count(ops, "search_nodes")
    if state["nodes"] > budget:
        return "BUDGET"
    m = sum(len(s) for s in adj.values()) // 2
    if m == 0:
        return list(chosen)
    if k <= 0:
        return None
    u = max(adj, key=lambda x: (len(adj[x]), -x))
    if len(adj[u]) * k < m:                      # k nodes cannot touch m edges
        return None
    for take in ([u], ordered(adj[u])):
        if len(take) > k:
            continue
        new = {x: set(s) for x, s in adj.items()}
        for t in take:
            for nb in new.pop(t, set()):
                if nb in new:
                    new[nb].discard(t)
        new = {x: s for x, s in new.items() if s}
        res = _branch(new, k - len(take), chosen + take, ops, state, budget)
        if res == "BUDGET":
            return res
        if res is not None:
            return res
    return None


def cover_brute(edges, nodes, k, ops=None, limit=16):
    if len(nodes) > limit:
        return "TOO_BIG"
    nodes = ordered(nodes)
    for size in range(k + 1):
        for mask in range(1 << len(nodes)):
            if bin(mask).count("1") != size:
                continue
            count(ops, "subsets_evaluated")
            chosen = {nodes[i] for i in range(len(nodes)) if (mask >> i) & 1}
            if all(u in chosen or v in chosen for u, v in edges):
                return ordered(chosen)
    return None


def cover_greedy(edges):
    """Rule of thumb: repeatedly take the node that touches the most uncovered edges."""
    left = [tuple(e) for e in edges]
    chosen = []
    while left:
        deg = {}
        for u, v in left:
            deg[u] = deg.get(u, 0) + 1
            deg[v] = deg.get(v, 0) + 1
        best = max(deg, key=lambda x: (deg[x], -x))
        chosen.append(best)
        left = [(u, v) for u, v in left if u != best and v != best]
    return ordered(chosen)


def matching_lower_bound(edges):
    """A maximal matching: any cover needs at least one node per matched edge."""
    used, size = set(), 0
    for u, v in edges:
        if u not in used and v not in used:
            used.add(u)
            used.add(v)
            size += 1
    return size


def covers_all(edges, cover):
    s = set(cover)
    return all(u in s or v in s for u, v in edges)


# ---------- module interface ----------
def solve_primary(part, ops=None):
    res = {"status": "OK"}
    if "rules" in part:
        res["safety"] = dpll(part["rules"], part["n_vars"], ops)
    if "ration_values" in part:
        res["rations"] = subset_sum_dp(part["ration_values"], part["target"], ops)
    if "sites" in part:
        hk = held_karp(part["sites"], ops)
        if hk:
            res["tour_length"], res["tour"], res["tour_exact"] = hk[0], hk[1], True
        else:
            res["tour_length"], res["tour"] = tour_heuristic(part["sites"], ops)
            res["tour_exact"] = False
    
    if "edges" in part:
        cover = vertex_cover_branch(part["edges"], part["k"], ops)

        if cover == "BUDGET":
            g = cover_greedy(part["edges"])
            res["cover"], res["cover_status"] = None, "BUDGET_EXCEEDED"
            res["greedy_cover_size"] = len(g)
            res["lower_bound"] = matching_lower_bound(part["edges"])
        else:
            minimal = True
            while isinstance(cover, list) and cover:
                smaller = vertex_cover_branch(
                    part["edges"], len(cover) - 1, ops
                )
                if smaller == "BUDGET":
                    minimal = False
                    break
                if smaller is None:
                    break
                cover = smaller

            res["cover"], res["cover_status"] = cover, (
                "FOUND" if cover is not None else "NONE"
            )
            res["cover_minimal"] = minimal
    return res


def solve_baseline(part, ops=None):
    res = {"status": "OK"}
    if "rules" in part:
        res["safety"] = sat_brute_force(part["rules"], part["n_vars"], ops)
    if "ration_values" in part:
        res["rations"] = subset_sum_brute(part["ration_values"], part["target"], ops)
    if "sites" in part:
        res["tour_length"], res["tour"] = tour_heuristic(part["sites"], ops)
    if "edges" in part:
        res["cover"] = cover_brute(part["edges"], part["nodes"], part["k"], ops)
    return res


def check_invariants(part, result):
    errors = []
    a = result.get("safety")
    if "rules" in part and isinstance(a, dict) and not rules_satisfied(part["rules"], a):
        errors.append("assignment breaks a safety rule")
    r = result.get("rations")
    if "ration_values" in part and isinstance(r, list):
        if sum(part["ration_values"][i] for i in r) != part["target"]:
            errors.append("rations do not sum to the target")
    if "tour" in result:
        if ordered(result["tour"]) != ordered(part["sites"]):
            errors.append("tour is not a permutation of the sites")
        elif tour_length(result["tour"], part["sites"]) != result["tour_length"]:
            errors.append("tour length does not match the tour")
    c = result.get("cover")
    if "edges" in part and isinstance(c, list):
        if not covers_all(part["edges"], c):
            errors.append("cover misses an edge")
        if len(c) > part["k"]:
            errors.append("cover is bigger than k")
    return errors


def part_from_case(case):
    part = {"sites": {s["site_no"]: (s["x"], s["y"]) for s in case["sites"]}}
    n_vars = case["meta"]["safety_vars"]
    part["rules"] = [[r["lit_1"], r["lit_2"], r["lit_3"]] for r in case["safety_rules"]]
    part["n_vars"] = n_vars
    rations = ordered(case["rations"], key=lambda r: r["item"])
    part["ration_values"] = [r["value"] for r in rations]
    part["target"] = case["meta"]["rations_target"]
    part["edges"] = [(e["u"], e["v"]) for e in case["sensor_edges"]]
    part["nodes"] = ordered({x for e in part["edges"] for x in e})
    part["k"] = case["meta"]["sensor_k"]
    return part


def run_on_case(case, ops=None):
    return solve_primary(part_from_case(case), ops)
