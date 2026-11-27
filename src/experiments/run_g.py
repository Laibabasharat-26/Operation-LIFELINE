"""Experiments for module G (matrix chain DP, drum DP vs baselines). Run: python -m src.experiments.run_g"""
from src.common import loader
from src.experiments import harness
from src.modules import g_chains as G
from src.common.sorting import ordered


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    ids = loader.list_cases(data)
    cases = [loader.get_case(data, i) for i in ids[20:46]]
    dims_all = []
    for c in cases:                                  # pooled chain: dims of consecutive cases joined
        dims_all += [r["dim"] for r in ordered(c["pipeline_dims"], key=lambda r: r["idx"])]
    big = max(cases, key=lambda c: len(c["drum_prices"]))
    prices = {r["length"]: r["price"] for r in big["drum_prices"]}
    q = 3 if args.quick else 5

    algs = {"chain DP": lambda inst, ops: G.chain_dp(inst, ops),
            "left-to-right": lambda inst, ops: G.chain_left_to_right(inst, ops)}
    harness.run_experiment("G", "chain_length", algs, [25 * 2 ** i for i in range(q)],
                           lambda n: dims_all[:n + 1], out=args.out)
    small = [4, 6, 8, 10, 12]
    algs = {"chain DP": lambda inst, ops: G.chain_dp(inst, ops),
            "recursion": lambda inst, ops: G.chain_recursion(inst, ops)}
    harness.run_experiment("G", "chain_length_small", algs, small[:3] if args.quick else small,
                           lambda n: dims_all[:n + 1], out=args.out)

    algs = {"drum DP": lambda inst, ops: G.drum_dp(prices, inst, ops),
            "greedy by price per length": lambda inst, ops: G.drum_greedy(prices, inst, ops)}
    top = max(prices)
    sizes = [top // 2 ** (4 - i) for i in range(5)][:q]
    harness.run_experiment("G", "drum_length", algs, sizes, lambda L: L, out=args.out)
    algs = {"drum DP": lambda inst, ops: G.drum_dp(prices, inst, ops),
            "recursion": lambda inst, ops: G.drum_recursion(prices, inst, ops)}
    harness.run_experiment("G", "drum_length_small", algs, [12, 14, 16, 18, 20][:q], lambda L: L, out=args.out)


if __name__ == "__main__":
    main()
