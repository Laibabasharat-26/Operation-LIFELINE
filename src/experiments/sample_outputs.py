"""Writes the campaign output of five cases (tier S, S, M, L and trap 47) into results/sample_outputs/.
Run: python -m src.experiments.sample_outputs [--data folder-or-xlsx]"""
import argparse
import io
import os
from contextlib import redirect_stdout

from src.campaign import cli
from src.common import loader

POSITIONS = [4, 14, 24, 44, 47]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None)
    ap.add_argument("--out", default=os.path.join("results", "sample_outputs"))
    a = ap.parse_args()
    ids = loader.list_cases(loader.load_auto(a.data))
    os.makedirs(a.out, exist_ok=True)
    for pos in POSITIONS:
        if pos >= len(ids):
            continue
        buf = io.StringIO()
        args = ["--case", ids[pos], "--baseline", "--days", "7"] + (["--data", a.data] if a.data else [])
        with redirect_stdout(buf):
            cli.main(args)
        path = os.path.join(a.out, "campaign_%s.txt" % ids[pos])
        with open(path, "w", encoding="utf-8") as f:
            f.write(buf.getvalue())
        print("wrote", path)


if __name__ == "__main__":
    main()
