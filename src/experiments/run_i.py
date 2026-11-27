"""Experiments for module I: closest pair, Karatsuba vs schoolbook. Run: python -m src.experiments.run_i"""
from src.experiments import harness
from src.modules import i_nearest as I


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    pool = harness.pooled(data)
    sites_all = pool["sites"]
    q = 3 if args.quick else 5

    algs = {"divide and conquer": lambda inst, ops: I.closest_dc(inst, ops),
            "brute force": lambda inst, ops: I.closest_brute(inst, ops)}
    harness.run_experiment("I", "n_sites", algs, harness.geometric(100)[:q],
                           lambda n: sites_all[:n], out=args.out)

    serials = "".join("%08d" % c["serial"] for c in pool["crates"])
    algs = {"Karatsuba": lambda inst, ops: I.karatsuba(I.to_limbs(inst[0]), I.to_limbs(inst[1]), ops),
            "schoolbook": lambda inst, ops: I.schoolbook(I.to_limbs(inst[0]), I.to_limbs(inst[1]), ops)}
    harness.run_experiment("I", "n_digits", algs, harness.geometric(1000)[:q],
                           lambda d: (serials[:d], serials[d:2 * d]), out=args.out)


if __name__ == "__main__":
    main()
