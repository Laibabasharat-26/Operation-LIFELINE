"""Campaign runs: primary against baseline on at least five cases (one tier L, one trap).
Writes one row per case and algorithm set into results.csv and prints the daily differences.
Run: python -m src.experiments.run_campaign"""
from src.common import loader
from src.campaign import coordinator
from src.experiments import harness


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    ids = loader.list_cases(data)
    # two tier S, one M, one L, one trap (47, best-looking-crate) - change if you like
    chosen = [ids[4], ids[14], ids[24], ids[44], ids[47]]
    for cid in chosen:
        case = loader.get_case(data, cid)
        for name, base in (("campaign primary", False), ("campaign baseline", True)):
            med, iqr, status = harness.run_timed(lambda: coordinator.run_campaign(case, base), repeats=3 if args.quick else 5)
            recs = coordinator.run_campaign(case, base)
            errs = sum(len(r["errors"]) for r in recs)
            value = sum(r["load_value"] or 0 for r in recs)
            harness.write_row({"module": "campaign", "experiment": "seven_days", "algorithm": name,
                               "instance": cid, "size": case["meta"]["tier"], "time_s": "%.6f" % med,
                               "time_iqr_s": "%.6f" % iqr, "ops": value, "status": "OK" if errs == 0 else "FAIL",
                               "note": "ops column = total value loaded over the week; %d invariant errors" % errs}, args.out)
            print(cid, name, "%.3fs" % med, "load value", value, "errors", errs)


if __name__ == "__main__":
    main()
