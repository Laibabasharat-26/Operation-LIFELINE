import unittest
from src.modules import a_inventory as A


def check_greedy_is_not_optimal(mod):
    """Classic trap: one tiny crate with the best ratio, two crates that fill half the truck each."""
    crates = [{"crate_id": 1, "weight": 1, "value": 10},
              {"crate_id": 2, "weight": 5, "value": 50},
              {"crate_id": 3, "weight": 5, "value": 50}]
    part = {"crates": crates, "capacity": 10}
    assert mod.solve_primary(part)["value"] == 100, "DP must find 100"
    assert mod.solve_baseline(part)["value"] == 60, "greedy takes the ratio-10 crates"


def check_small_exact(mod):
    crates = [{"crate_id": i + 1, "weight": w, "value": v} for i, (w, v) in enumerate([(2, 3), (3, 4), (4, 5), (5, 6)])]
    part = {"crates": crates, "capacity": 5}
    r = mod.solve_primary(part)
    assert r["value"] == 7 and r["chosen"] == [1, 2], r
    assert mod.check_invariants(part, r) == []


class TestA(unittest.TestCase):
    def test_greedy_not_optimal(self):
        check_greedy_is_not_optimal(A)

    def test_small_exact(self):
        check_small_exact(A)

    def test_capacity_zero(self):
        r = A.solve_primary({"crates": [{"crate_id": 1, "weight": 1, "value": 5}], "capacity": 0})
        self.assertEqual((r["value"], r["chosen"]), (0, []))

    def test_nothing_fits_and_empty(self):
        r = A.solve_primary({"crates": [{"crate_id": 1, "weight": 9, "value": 5}], "capacity": 3})
        self.assertEqual(r["status"], "NOTHING_FITS")
        self.assertEqual(A.solve_primary({"crates": [], "capacity": 5})["value"], 0)

    def test_invalid_capacity(self):
        self.assertEqual(A.solve_primary({"crates": [], "capacity": -1})["status"], "INVALID")

    def test_ratio_compare_is_exact(self):
        # 1/3 and 333333333333333/999999999999999 are equal as fractions; tie goes to the smaller id
        crates = [{"crate_id": 1, "weight": 3, "value": 1},
                  {"crate_id": 2, "weight": 999999999999999, "value": 333333333333333}]
        r = A.solve_baseline({"crates": crates, "capacity": 3})
        self.assertEqual(r["chosen"], [1])

    def test_invariants_catch_overload(self):
        part = {"crates": [{"crate_id": 1, "weight": 5, "value": 5}], "capacity": 3}
        bad = {"chosen": [1], "value": 5, "weight": 5}
        self.assertTrue(A.check_invariants(part, bad))

    def test_malformed_crate_is_skipped_not_fatal(self):
        r = A.solve_primary({"crates": [{"crate_id": 1}, {"crate_id": 2, "weight": 3, "value": 7}], "capacity": 5})
        self.assertEqual(r["chosen"], [2])
        r = A.solve_baseline({"crates": [{"crate_id": 1, "weight": None, "value": 4}], "capacity": 5})
        self.assertEqual(r["chosen"], [])

    def test_bad_capacity_gives_invalid_status(self):
        for bad in (None, -1, "5"):
            self.assertEqual(A.solve_primary({"crates": [], "capacity": bad})["status"], "INVALID")
            self.assertEqual(A.solve_baseline({"crates": [], "capacity": bad})["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
