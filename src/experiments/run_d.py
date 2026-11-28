"""Experiments for module D (heap vs linear scan). Run: python -m src.experiments.run_d"""
from src.experiments import harness
from src.modules import d_queue as D


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    alarms_all = harness.pooled(data)["incidents"]

    def build(n):
        return {"alarms": alarms_all[:n]}

    sizes = harness.geometric(250)[:3 if args.quick else 5]
    algs = {"binary heap": lambda inst, ops: D.solve_primary(inst, ops),
            "linear scan": lambda inst, ops: D.solve_baseline(inst, ops)}
    harness.run_experiment("D", "n_alarms", algs, sizes, build, out=args.out)


if __name__ == "__main__":
    main()
