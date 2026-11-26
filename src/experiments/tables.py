"""Comparison tables and growth fits from results/results.csv (nothing is typed by hand).
Writes into results/tables/:
  <module>_<experiment>.md   time and operations by size for every algorithm, and the ratio to the fastest
  fits.csv                   slope (power law) or base (exponential), 95% CI, R^2 for every series with 5+ sizes
  system.txt                the machine and the Python version the timings were made on
Run: python -m src.experiments.tables [results/results.csv]"""
import csv
import os
import platform
import sys

from src.common.sorting import ordered
from src.experiments import fit


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def system_info():
    lines = ["python: " + sys.version.replace("\n", " "), "implementation: " + platform.python_implementation(),
             "system: %s %s" % (platform.system(), platform.release()), "machine: " + platform.machine(),
             "processor: " + (platform.processor() or "unknown"), "cpu count: %s" % os.cpu_count()]
    return "\n".join(lines) + "\n"


def series_of(rows):
    """{(module, experiment): {algorithm: [(size, row)]}} for the rows with a time."""
    out = {}
    for r in rows:
        key = (r["module"], r["experiment"])
        out.setdefault(key, {}).setdefault(r["algorithm"], []).append(r)
    return out


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def table_markdown(key, algs):
    names = ordered(algs)
    sizes = ordered({_num(r["size"]) for rows in algs.values() for r in rows})
    lines = ["# Module %s, experiment %s" % key, "",
             "| size | " + " | ".join("%s time (s)" % n for n in names) + " | " +
             " | ".join("%s ops" % n for n in names) + " | slowest / fastest |",
             "|" + "---|" * (2 * len(names) + 2)]
    for s in sizes:
        times, ops = [], []
        for n in names:
            row = next((r for r in algs[n] if _num(r["size"]) == s), None)
            ok = row is not None and row["status"] == "OK"
            times.append(_num(row["time_s"]) if ok else None)
            ops.append(row["ops"] if ok else (row["status"] if row else "-"))
        good = [t for t in times if t]
        ratio = "%.2f" % (max(good) / min(good)) if len(good) > 1 else "-"
        lines.append("| %d | " % s + " | ".join("%.6f" % t if t is not None else "DNF" for t in times) + " | " +
                     " | ".join(str(o) for o in ops) + " | " + ratio + " |")
    lines += ["", "Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread)."]
    return "\n".join(lines) + "\n"


def fit_rows(all_series):
    out = []
    for (module, experiment), algs in all_series.items():
        for name, rows in algs.items():
            pts = ordered([(_num(r["size"]), _num(r["time_s"])) for r in rows if r["status"] == "OK" and _num(r["time_s"])])
            if len(pts) < 5:
                continue
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            try:
                p = fit.report(xs, ys, "power")
                e = fit.report(xs, ys, "exponential")
            except ValueError:
                continue
            out.append({"module": module, "experiment": experiment, "algorithm": name, "points": len(pts),
                        "power_slope": "%.3f" % p["slope"], "power_ci95": "%.3f" % p["ci95"], "power_r2": "%.4f" % p["r2"],
                        "exp_base": "%.4f" % e["base"], "exp_r2": "%.4f" % e["r2"],
                        "better_fit": "power" if p["r2"] >= e["r2"] else "exponential"})
    return out


def main(path="results/results.csv", outdir="results/tables"):
    rows = read_rows(path)
    os.makedirs(outdir, exist_ok=True)
    # the campaign rows have a tier letter as size and are not a size-against-time series
    all_series = {k: v for k, v in series_of(rows).items() if k[0] != "campaign"}
    for key, algs in all_series.items():
        with open(os.path.join(outdir, "%s_%s.md" % key), "w", encoding="utf-8") as f:
            f.write(table_markdown(key, algs))
    fits = fit_rows(all_series)
    with open(os.path.join(outdir, "fits.csv"), "w", newline="") as f:
        cols = ["module", "experiment", "algorithm", "points", "power_slope", "power_ci95", "power_r2",
                "exp_base", "exp_r2", "better_fit"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(fits)
    with open(os.path.join(outdir, "system.txt"), "w", encoding="utf-8") as f:
        f.write(system_info())
    print("wrote %d tables, %d fits, system.txt into %s" % (len(all_series), len(fits), outdir))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
