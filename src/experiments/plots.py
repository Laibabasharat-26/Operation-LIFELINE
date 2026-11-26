"""Plots from results.csv: time against size on log-log axes, one line per algorithm.
Writes <name>.png and <name>.txt (the caption) into results/plots/."""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.experiments import fit


def read_rows(path="results/results.csv"):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def plot_experiment(module, experiment, path="results/results.csv", outdir="results/plots", what="time_s"):
    rows = [r for r in read_rows(path) if r["module"] == module and r["experiment"] == experiment
            and r["status"] == "OK"]
    if not rows:
        print("no rows for", module, experiment)
        return None
    os.makedirs(outdir, exist_ok=True)
    series = {}
    for r in rows:
        series.setdefault(r["algorithm"], []).append((float(r["size"]), float(r[what]) if r[what] else None))
    fig, ax = plt.subplots(figsize=(6, 4))
    notes = []
    for name, pts in sorted(series.items()):
        pts = sorted(p for p in pts if p[1] and p[1] > 0)
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=name)
        if len(pts) >= 5:
            f = fit.report([p[0] for p in pts], [p[1] for p in pts])
            notes.append("%s: slope %.2f +/- %.2f (95%% CI), R^2 %.3f" % (name, f["slope"], f["ci95"], f["r2"]))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("input size n (elements)")
    ax.set_ylabel("median time (seconds)" if what == "time_s" else what)
    ax.set_title("%s: %s" % (module, experiment))
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    name = "%s_%s_%s" % (module, experiment, what)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, name + ".png"), dpi=150)
    plt.close(fig)
    caption = "Figure: %s, %s. Median of 5 runs against input size, log-log axes. %s" % (
        module, experiment, " ".join(notes))
    with open(os.path.join(outdir, name + ".txt"), "w") as f:
        f.write(caption + "\n")
    return name


def plot_all(path="results/results.csv"):
    seen = sorted({(r["module"], r["experiment"]) for r in read_rows(path)})
    for m, e in seen:
        if m == "campaign":      # size column holds the tier letter, nothing to plot against size
            continue
        plot_experiment(m, e, path)


if __name__ == "__main__":
    plot_all(sys.argv[1] if len(sys.argv) > 1 else "results/results.csv")
