import unittest
from src.modules import c_scheduling as C


def W(i, s, f, v=1):
    return {"window_id": i, "start": s, "finish": f, "value": v}


def check_touching_is_compatible(mod):
    r = mod.greedy_count([W(1, 0, 10), W(2, 10, 20)])
    assert r["count"] == 2, "windows that touch must both be staffed"
    assert mod.weighted_dp([W(1, 0, 10, 5), W(2, 10, 20, 5)])["value"] == 10


class TestC(unittest.TestCase):
    def test_touching(self):
        check_touching_is_compatible(C)

    def test_overlap_not_allowed(self):
        self.assertEqual(C.greedy_count([W(1, 0, 10), W(2, 9, 20)])["count"], 1)

    def test_greedy_not_optimal_for_value(self):
        ws = [W(1, 0, 10, 100), W(2, 0, 5, 1), W(3, 5, 10, 1)]
        self.assertEqual(C.greedy_count(ws)["count"], 2)       # count: two small ones
        self.assertEqual(C.weighted_dp(ws)["value"], 100)      # value: the big one
        self.assertEqual(C.greedy_by_value(ws)["value"], 100)

    def test_dp_beats_value_greedy(self):
        ws = [W(1, 0, 6, 10), W(2, 0, 3, 7), W(3, 3, 6, 7)]
        self.assertEqual(C.weighted_dp(ws)["value"], 14)
        self.assertEqual(C.greedy_by_value(ws)["value"], 10)

    def test_tie_by_window_id(self):
        r = C.greedy_count([W(5, 0, 10), W(2, 0, 10)])
        self.assertEqual(r["chosen"], [2])

    def test_unavailable_windows(self):
        r = C.solve_primary({"windows": [W(1, 0, 10), W(2, 10, 20)], "unavailable": {1}})
        self.assertEqual(r["count_set"], [2])

    def test_empty(self):
        r = C.solve_primary({"windows": []})
        self.assertEqual((r["count"], r["value"]), (0, 0))

    def test_brute_force_matches(self):
        ws = [W(1, 0, 4, 3), W(2, 3, 8, 9), W(3, 8, 10, 2), W(4, 1, 2, 4)]
        bf = C.brute_force(ws)
        self.assertEqual(bf["count"], C.greedy_count(ws)["count"])
        self.assertEqual(bf["value"], C.weighted_dp(ws)["value"])

    def test_brute_force_too_big(self):
        self.assertEqual(C.brute_force([W(i, i, i + 1) for i in range(30)])["status"], "TOO_BIG")

    def test_invariants_catch_overlap(self):
        part = {"windows": [W(1, 0, 10), W(2, 5, 15)]}
        bad = {"count_set": [1, 2], "value_set": []}
        self.assertTrue(C.check_invariants(part, bad))


if __name__ == "__main__":
    unittest.main()
