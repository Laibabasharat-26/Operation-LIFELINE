"""Tests for the experiment tools: the 5-minute stop, the results.csv columns, and the growth fit."""
import csv
import math
import os
import tempfile
import time
import unittest

from src.experiments import fit, harness


class TestHarness(unittest.TestCase):
    def test_slow_run_is_stopped_and_reported_as_dnf(self):
        t0 = time.perf_counter()
        med, iqr, status = harness.run_timed(lambda: [i for i in range(10 ** 9)], repeats=5, limit=0.3)
        self.assertEqual(status, "DNF")
        self.assertIsNone(med)
        self.assertLess(time.perf_counter() - t0, 5)            # stopped, not run to the end

    def test_quick_run_reports_median_and_iqr(self):
        med, iqr, status = harness.run_timed(lambda: sum(range(2000)), repeats=5, limit=5)
        self.assertEqual(status, "OK")
        self.assertGreater(med, 0)
        self.assertGreaterEqual(iqr, 0)

    def test_quartile_interpolation(self):
        self.assertEqual(harness._quartile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertEqual(harness._quartile([1, 2, 3, 4], 0.25), 1.75)

    def test_dnf_stops_larger_sizes_of_the_same_algorithm(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "r.csv")
            algs = {"slow": lambda inst, ops: [i for i in range(10 ** 9)], "fast": lambda inst, ops: sum(range(100))}
            harness.run_experiment("T", "x", algs, [1, 2, 3], lambda n: n, out=out, repeats=2, memory=False, limit=0.2)
            with open(out, newline="") as f:
                rows = list(csv.DictReader(f))
        slow = [r["status"] for r in rows if r["algorithm"] == "slow"]
        fast = [r["status"] for r in rows if r["algorithm"] == "fast"]
        self.assertEqual(slow, ["DNF", "DNF", "DNF"])
        self.assertEqual(fast, ["OK", "OK", "OK"])

    def test_results_columns_are_exactly_the_planned_ones(self):
        self.assertEqual(harness.COLUMNS, ["module", "experiment", "algorithm", "instance", "size", "size2", "time_s",
                                           "time_iqr_s", "ops", "mem_bytes", "status", "note"])

    def test_note_column_holds_the_counters(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "r.csv")

            def alg(inst, ops):
                if ops is not None:
                    ops.add("edges_examined", 7)
                    ops.add("relaxations", 2)
            harness.run_experiment("T", "x", {"a": alg}, [1], lambda n: n, out=out, repeats=1, memory=False)
            with open(out, newline="") as f:
                row = next(csv.DictReader(f))
        self.assertEqual(row["ops"], "9")
        self.assertEqual(row["note"], "ops: edges_examined=7, relaxations=2")


class TestFit(unittest.TestCase):
    def test_recovers_a_known_exponent(self):
        sizes = [100, 200, 400, 800, 1600]
        f = fit.fit_loglog(sizes, [3e-9 * n ** 2 for n in sizes])
        self.assertAlmostEqual(f["slope"], 2.0, places=6)
        self.assertAlmostEqual(f["r2"], 1.0, places=9)
        self.assertAlmostEqual(f["predict"](3200) / (3e-9 * 3200 ** 2), 1.0, places=6)

    def test_recovers_an_exponential_base(self):
        sizes = [10, 12, 14, 16, 18]
        f = fit.fit_semilog(sizes, [1e-6 * 1.5 ** k for k in sizes])
        self.assertAlmostEqual(f["base"], 1.5, places=6)

    def test_needs_five_sizes(self):
        with self.assertRaises(ValueError):
            fit.fit_loglog([1, 2, 3, 4], [1, 2, 3, 4])

    def test_zero_time_is_rejected_with_a_clear_message(self):
        with self.assertRaises(ValueError):
            fit.fit_loglog([1, 2, 3, 4, 5], [0.0, 1, 2, 3, 4])

    def test_t_table(self):
        self.assertEqual(fit.t975(3), 3.182)             # 5 sizes: 3 degrees of freedom
        self.assertEqual(fit.t975(12), 2.179)
        self.assertEqual(fit.t975(35), 2.021)
        self.assertEqual(fit.t975(1000), 1.960)
        self.assertTrue(math.isnan(fit.t975(0)))

    def test_noisy_data_gives_a_wider_interval_and_lower_r2(self):
        sizes = [100, 200, 400, 800, 1600]
        clean = fit.fit_loglog(sizes, [n * 1e-6 for n in sizes])
        noisy = fit.fit_loglog(sizes, [n * 1e-6 * f for n, f in zip(sizes, [1.0, 1.4, 0.8, 1.3, 0.9])])
        self.assertGreater(noisy["ci95"], clean["ci95"])
        self.assertLess(noisy["r2"], clean["r2"])



class TestTables(unittest.TestCase):
    def test_tables_and_fits_come_from_the_csv(self):
        from src.experiments import tables
        with tempfile.TemporaryDirectory() as folder:
            src = os.path.join(folder, "r.csv")
            for n in (100, 200, 400, 800, 1600):
                for alg, c in (("fast", 1e-9), ("slow", 4e-9)):
                    harness.write_row({"module": "T", "experiment": "x", "algorithm": alg, "instance": "i", "size": n,
                                       "time_s": "%.9f" % (c * n * n), "time_iqr_s": "0", "ops": n * n,
                                       "status": "OK", "note": ""}, src)
            tables.main(src, os.path.join(folder, "tables"))
            with open(os.path.join(folder, "tables", "fits.csv"), newline="") as f:
                fits = list(csv.DictReader(f))
            self.assertEqual({r["algorithm"] for r in fits}, {"fast", "slow"})
            self.assertTrue(all(abs(float(r["power_slope"]) - 2) < 0.01 for r in fits))
            self.assertTrue(os.path.exists(os.path.join(folder, "tables", "T_x.md")))
            self.assertTrue(os.path.exists(os.path.join(folder, "tables", "system.txt")))


if __name__ == "__main__":
    unittest.main()
