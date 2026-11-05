
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VALIDATOR = ROOT / "validator" / "validate.py"


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def run(*args):
    return subprocess.run([sys.executable, str(VALIDATOR), *args], capture_output=True,
                          encoding="utf-8", errors="replace", cwd=ROOT)


def main():
    report, failures = [], 0

    report.append("=" * 70)
    report.append("1. cases.xlsx (strict run, all 50 cases and the variety rules)")
    report.append("=" * 70)
    main_run = run("cases.xlsx")
    report.append(main_run.stdout.rstrip())
    if main_run.returncode != 0:
        failures += 1
        report.append("EXPECTATION FAILED: cases.xlsx must pass for all 50 cases")

    report.append("")
    report.append("=" * 70)
    report.append("2. valid test cases (14-04 and 14-07), run with --allow-partial")
    report.append("=" * 70)
    valid = run(rel(HERE / "valid_cases.xlsx"), "--allow-partial")
    report.append(valid.stdout.rstrip())
    if valid.returncode != 0:
        failures += 1
        report.append("EXPECTATION FAILED: valid_cases.xlsx must pass")

    report.append("")
    report.append("=" * 70)
    report.append("3. broken copies, each one must be rejected by the rule in its file name")
    report.append("=" * 70)
    summary = []

    for path in sorted(HERE.glob("broken_*.xlsx")):
        expected = path.stem.split("__")[1]
        result = run(rel(path), "--allow-partial")

        hit = next((line.strip() for line in result.stdout.splitlines()
                    if line.lstrip().startswith(expected + ":")
                    or line.startswith(f"WORKBOOK: {expected}:")), None)

        if result.returncode == 1 and hit:
            summary.append(f"REJECTED: {path.name} ({hit[:150]})")
        else:
            failures += 1
            summary.append(f"NOT REJECTED AS EXPECTED: {path.name} (expected {expected}, exit code {result.returncode})")

    report.extend(summary)
    report.append("")
    report.append(f"Broken copies checked: {len(summary)}. Expectations failed: {failures}.")
    report.append("ALL EXPECTATIONS MET" if failures == 0 else "SOME EXPECTATIONS FAILED")

    text = "\n".join(report) + "\n"

    with open(ROOT / "validation_report.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    print("\n".join(summary))
    print(f"Wrote validation_report.txt. Expectations failed: {failures}.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
