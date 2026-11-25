import unittest
from src.modules import f_network as F

LOCS = [{"loc_id": i, "type": "J", "penalty": 0} for i in range(5)]


def road(n, u, v, cable):
    return {"road_no": n, "u": u, "v": v, "minutes": 1, "cable": cable}


class TestF(unittest.TestCase):
    def test_small_mst(self):
        roads = [road(0, 0, 1, 4), road(1, 1, 2, 1), road(2, 0, 2, 2), road(3, 2, 3, 7), road(4, 3, 4, 3), road(5, 1, 4, 9)]
        p = {"locations": LOCS, "roads": roads, "blocked": set()}
        r = F.solve_primary(p)
        self.assertEqual(r["total_cable"], 1 + 2 + 3 + 7)
        self.assertEqual(F.solve_baseline(p)["total_cable"], r["total_cable"])
        self.assertEqual(F.check_invariants(p, r), [])

    def test_disconnected_after_closures(self):
        roads = [road(0, 0, 1, 4), road(1, 1, 2, 1), road(2, 3, 4, 2)]
        p = {"locations": LOCS, "roads": roads, "blocked": {1}}
        r = F.solve_primary(p)
        self.assertEqual((r["reachable"], r["chosen"], r["total_cable"]), (2, [0], 4))
        self.assertEqual(F.solve_baseline(p)["total_cable"], 4)

    def test_only_hq_reachable(self):
        p = {"locations": LOCS, "roads": [road(0, 1, 2, 5)], "blocked": set()}
        r = F.solve_primary(p)
        self.assertEqual((r["reachable"], r["chosen"], r["total_cable"]), (1, [], 0))

    def test_tie_by_road_no(self):
        roads = [road(5, 0, 1, 3), road(2, 0, 1, 3)]
        r = F.solve_primary({"locations": LOCS[:2], "roads": roads, "blocked": set()})
        self.assertEqual(r["chosen"], [2])

    def test_invariants_catch_cycle(self):
        roads = [road(0, 0, 1, 1), road(1, 1, 2, 1), road(2, 0, 2, 1)]
        p = {"locations": LOCS[:3], "roads": roads, "blocked": set()}
        bad = {"chosen": [0, 1, 2], "total_cable": 3}
        self.assertTrue(F.check_invariants(p, bad))


class TestFNeverCrash(unittest.TestCase):
    def test_f_without_hq_location(self):
        r = F.solve_primary({"locations": [{"loc_id": 3}], "roads": []})
        self.assertEqual(r["status"], "NO_HQ")
        self.assertEqual(F.check_invariants({"locations": [{"loc_id": 3}], "roads": []}, r), [])
        self.assertEqual(F.solve_baseline({"locations": [], "roads": []})["status"], "NO_HQ")

    def test_f_reports_components_it_skipped(self):
        locs = [{"loc_id": i} for i in range(5)]
        roads = [{"road_no": 1, "u": 0, "v": 1, "cable": 4, "minutes": 1},
                 {"road_no": 2, "u": 2, "v": 3, "cable": 1, "minutes": 1}]       # {2,3} and {4} are cut off
        for solve in (F.solve_primary, F.solve_baseline):
            r = solve({"locations": locs, "roads": roads})
            self.assertEqual((r["reachable"], r["total_cable"], r["components_skipped"]), (2, 4, 2))


if __name__ == "__main__":
    unittest.main()
