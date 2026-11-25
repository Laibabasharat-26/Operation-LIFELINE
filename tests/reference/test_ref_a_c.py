"""Reference checks for A and C: the tier S claims and brute force (kept separate from src/)."""
import unittest

from src.modules import a_inventory as A, c_scheduling as C
from tests import helpers


class TestRefAC(unittest.TestCase):
    @helpers.need_data
    def test_claims_tier_s(self):
        d = helpers.data()
        checked = 0
        for cid in helpers.tier_s_ids():
            claim = d["claims"].get(cid)
            if not claim:
                continue
            c = helpers.case(cid)
            part = {"crates": c["crates"], "capacity": c["meta"]["capacity"]}
            self.assertEqual(A.solve_primary(part)["value"], claim[0]["cargo_opt"], cid)
            r = C.solve_primary({"windows": c["windows"]})
            self.assertEqual(r["count"], claim[0]["window_count_opt"], cid)
            self.assertEqual(r["value"], claim[0]["window_value_opt"], cid)
            checked += 1
        self.assertGreater(checked, 0)

    @helpers.need_data
    def test_brute_force_agrees_on_small_cases(self):
        n = 0
        for cid in helpers.tier_s_ids():
            c = helpers.case(cid)
            part = {"crates": c["crates"], "capacity": c["meta"]["capacity"]}
            bf = A.brute_force(part, limit=16)
            if bf["status"] == "OK":
                self.assertEqual(bf["value"], A.solve_primary(part)["value"], cid)
                n += 1
            wb = C.brute_force(c["windows"], limit=16)
            if wb["status"] == "OK":
                self.assertEqual(wb["count"], C.greedy_count(c["windows"])["count"], cid)
                self.assertEqual(wb["value"], C.weighted_dp(c["windows"])["value"], cid)
        self.assertGreater(n, 0)

    @helpers.need_data
    def test_trap_47_greedy_fails_dp_wins(self):
        c = helpers.case("14-47")
        part = {"crates": c["crates"], "capacity": c["meta"]["capacity"]}
        self.assertEqual(A.solve_primary(part)["value"], 184)
        self.assertEqual(A.solve_baseline(part)["value"], 110)

    @helpers.need_data
    def test_trap_46_sorted_input_is_fine(self):
        c = helpers.case("14-46")
        part = {"crates": c["crates"], "capacity": c["meta"]["capacity"]}
        r = A.solve_primary(part)
        self.assertEqual(A.check_invariants(part, r), [])
        self.assertGreaterEqual(r["value"], A.solve_baseline(part)["value"])


if __name__ == "__main__":
    unittest.main()
