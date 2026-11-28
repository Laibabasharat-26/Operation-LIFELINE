"""Experiments for module F (Kruskal vs Prim). Run: python -m src.experiments.run_f"""
from src.common import synth_graph
from src.common.sorting import ordered
from src.experiments import harness
from src.modules import f_network as F


def main():
    args = harness.parse_args()

    def build(V):
        locs, roads = synth_graph.make_graph(V, seed=14)
        return {"locations": locs, "roads": roads, "blocked": set()}

    sizes = harness.geometric(250)[:3 if args.quick else 5]
    algs = {"Kruskal": lambda inst, ops: F.solve_primary(inst, ops),
            "Prim (own heap)": lambda inst, ops: F.solve_baseline(inst, ops)}
    harness.run_experiment("F", "n_locations", algs, sizes, build, instance="synthetic", out=args.out)

    # F-2 edge_density: V = 1000, extra-road ratio 0.2, 1, 3, 9. size = number of roads E, size2 = V.
    # The real data has at most 3 V roads, so the ratio 9 is outside the data.
    graphs = {}
    for ratio in (0.2, 1, 3, 9)[:3 if args.quick else 4]:
        locs, roads = synth_graph.make_graph(1000, seed=14, extra_ratio=ratio)
        graphs[len(roads)] = {"locations": locs, "roads": roads, "blocked": set()}
    harness.run_experiment("F", "edge_density", algs, ordered(graphs), lambda E_: graphs[E_],
                           instance="synthetic V=1000", size2=1000, out=args.out)


if __name__ == "__main__":
    main()