"""Bad or extreme input must give a clear result (None, empty, a status string), never a crash
(plan, rule 7). Each case here crashed in the first version of the code."""
import unittest

from src.modules import a_inventory as A, b_routes as B


class TestNeverCrashAB(unittest.TestCase):
    def test_a_baseline_with_missing_capacity(self):
        self.assertEqual(A.solve_baseline({"crates": [{"crate_id": 1, "weight": 1, "value": 1}],
                                           "capacity": None})["status"], "INVALID")

    def test_b_road_to_a_missing_location_is_ignored(self):
        r = B.solve_primary({"locations": [{"loc_id": 0, "penalty": 0}, {"loc_id": 1, "penalty": 0}],
                             "roads": [{"road_no": 1, "u": 0, "v": 5, "minutes": 3},
                                       {"road_no": 2, "u": 0, "v": 1, "minutes": 4}],
                             "source": 0, "target": 1})
        self.assertEqual(r["status"], "OK")
        self.assertEqual(r["cost"], 4)


if __name__ == "__main__":
    unittest.main()
