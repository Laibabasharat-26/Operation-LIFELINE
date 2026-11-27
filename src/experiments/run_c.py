"""Experiments for module C (greedy + weighted DP vs greedy-by-value; brute force on small n).
Run: python -m src.experiments.run_c"""
from src.experiments import harness
from src.modules import c_scheduling as C


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    windows_all = harness.pooled(data)["windows"]

    def build(n):
        return {"windows": windows_all[:n]}

    sizes = harness.geometric(100)[:3 if args.quick else 5]
    algs = {"greedy finish + weighted DP": lambda inst, ops: C.solve_primary(inst, ops),
            "greedy by value": lambda inst, ops: C.solve_baseline(inst, ops)}
    harness.run_experiment("C", "n_windows", algs, sizes, build, out=args.out)
    small = [8, 10, 12, 14, 16]
    algs2 = {"greedy finish + weighted DP": lambda inst, ops: C.solve_primary(inst, ops),
             "brute force": lambda inst, ops: C.brute_force(inst["windows"], None, ops)}
    harness.run_experiment("C", "n_windows_small", algs2, small[:3] if args.quick else small,
                           lambda n: {"windows": windows_all[:n]}, out=args.out)


if __name__ == "__main__":
    main()
