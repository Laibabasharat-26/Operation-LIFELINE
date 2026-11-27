"""Experiments for module B (Dijkstra vs Bellman-Ford, BFS). Run: python -m src.experiments.run_b"""
from src.common import synth_graph
from src.experiments import harness
from src.modules import b_routes as B


def main():
    args = harness.parse_args()

    def build(V):
        locs, roads = synth_graph.make_graph(V, seed=14)
        return {"locations": locs, "roads": roads, "blocked": set(), "source": 0, "target": V - 1}

    def bfs_only(inst, ops):
        adj = B.build_adjacency(inst["locations"], inst["roads"])
        return B.bfs(adj, 0, ops)

    sizes = harness.geometric(250)[:3 if args.quick else 5]
    algs = {"Dijkstra + BFS (own heap)": lambda inst, ops: B.solve_primary(inst, ops),
            "Bellman-Ford": lambda inst, ops: B.solve_baseline(inst, ops),
            "BFS only": bfs_only}
    harness.run_experiment("B", "n_locations", algs, sizes, build, instance="synthetic", out=args.out)


if __name__ == "__main__":
    main()
