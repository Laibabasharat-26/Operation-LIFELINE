"""Experiments for module H: DPLL, subset-sum DP, Held-Karp, cover branching.
Sizes come from real cases (spaced by size). Run: python -m src.experiments.run_h"""
from src.common import loader
from src.experiments import harness
from src.modules import h_hard as H
from src.common.sorting import ordered


def spaced(items, k):
    items = ordered(items)
    if len(items) <= k:
        return items
    return [items[round(i * (len(items) - 1) / (k - 1))] for i in range(k)]


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    ids = loader.list_cases(data)
    q = 3 if args.quick else 5
    parts = {}
    for cid in ids[:46]:
        parts[cid] = H.part_from_case(loader.get_case(data, cid))

    # safety rules: size = number of switches (real cases)
    chosen = spaced([(p["n_vars"], cid) for cid, p in parts.items() if p["rules"]], q)
    algs = {"DPLL": lambda inst, ops: H.dpll(inst["rules"], inst["n_vars"], ops)}
    harness.run_experiment("H", "safety_switches", algs, [n for n, _ in chosen],
                           lambda n: parts[dict((a, b) for a, b in chosen)[n]], instance="real cases", out=args.out)
    small = [(p["n_vars"], cid) for cid, p in parts.items() if p["rules"] and p["n_vars"] <= 14]
    chosen = spaced(small, q)
    algs = {"DPLL": lambda inst, ops: H.dpll(inst["rules"], inst["n_vars"], ops),
            "brute force": lambda inst, ops: H.sat_brute_force(inst["rules"], inst["n_vars"], ops)}
    harness.run_experiment("H", "safety_switches_small", algs, [n for n, _ in chosen],
                           lambda n: parts[dict((a, b) for a, b in chosen)[n]], instance="tier S", out=args.out)

    # rations: size = number of items
    chosen = spaced([(len(p["ration_values"]), cid) for cid, p in parts.items() if p["ration_values"]], q)
    algs = {"subset-sum DP": lambda inst, ops: H.subset_sum_dp(inst["ration_values"], inst["target"], ops)}
    harness.run_experiment("H", "ration_items", algs, [n for n, _ in chosen],
                           lambda n: parts[dict((a, b) for a, b in chosen)[n]], instance="real cases", out=args.out)

    # tour: first n sites of the biggest case, Held-Karp against nearest neighbour + 2-opt
    bigid = max(parts, key=lambda c: len(parts[c]["sites"]))
    sites_all = {k: parts[bigid]["sites"][k] for k in ordered(parts[bigid]["sites"])}
    keys = ordered(sites_all)

    def build_sites(n):
        return {k: sites_all[k] for k in keys[:n]}

    algs = {"Held-Karp": lambda inst, ops: H.held_karp(inst, ops, limit=16),
            "nearest neighbour + 2-opt": lambda inst, ops: H.tour_heuristic(inst, ops)}
    harness.run_experiment("H", "tour_sites", algs, [6, 8, 10, 12, 13][:q], build_sites, out=args.out)

    # cover on random cubic graphs with k = (smallest cover size) - 1: no cover exists, so the whole search
    # tree is visited. The real cases are planted and easy (a handful of nodes), so they cannot show growth.
    import random
    from src.common.counters import Ops

    def cubic(n, seed=14):
        rng = random.Random(seed * 1000 + n)
        edges = set()
        for _ in range(3):
            perm = list(range(n))
            rng.shuffle(perm)
            for i in range(0, n - 1, 2):
                edges.add((min(perm[i], perm[i + 1]), max(perm[i], perm[i + 1])))
        return ordered(edges)

    hard = {}
    for n in [26, 32, 38, 44, 50, 56][:q + 1]:
        edges = cubic(n)
        k = n // 3
        while True:
            res = H.vertex_cover_branch(edges, k)
            if res is not None and res != "BUDGET":
                break
            k += 1
        hard[k - 1] = {"edges": edges, "k": k - 1}
    algs = {"branching": lambda inst, ops: H.vertex_cover_branch(inst["edges"], inst["k"], ops)}
    harness.run_experiment("H", "cover_k_hard", algs, ordered(hard)[:q], lambda k: hard[k],
                           instance="random cubic graphs, k = minimum - 1 (infeasible)", out=args.out)

    # cover: size = k
    chosen = spaced([(p["k"], cid) for cid, p in parts.items() if p["edges"] and p["k"] <= 20], q)
    algs = {"branching": lambda inst, ops: H.vertex_cover_branch(inst["edges"], inst["k"], ops)}
    harness.run_experiment("H", "cover_k", algs, [k for k, _ in chosen],
                           lambda k: parts[dict((a, b) for a, b in chosen)[k]], instance="real cases", out=args.out)


if __name__ == "__main__":
    main()
