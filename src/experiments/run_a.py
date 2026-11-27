"""Experiments for module A (knapsack DP vs greedy). Run: python -m src.experiments.run_a
Write your prediction in prediction_log.md and commit it BEFORE you run this."""
from src.experiments import harness
from src.modules import a_inventory as A


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    pool = harness.pooled(data)
    crates_all = pool["crates"]
    # capacity grows with n: same capacity-to-total-weight ratio as the first pooled case (see CHANGES.md)
    ratio = 0.35

    def build(n):
        crates = crates_all[:n]
        return {"crates": crates, "capacity": max(20, min(7462, int(ratio * sum(c["weight"] for c in crates))))}

    sizes = harness.geometric(100)[:3 if args.quick else 5]
    algs = {"knapsack DP": lambda inst, ops: A.solve_primary(inst, ops),
            "greedy by ratio": lambda inst, ops: A.solve_baseline(inst, ops)}
    harness.run_experiment("A", "n_crates", algs, sizes, build, out=args.out)


if __name__ == "__main__":
    main()
