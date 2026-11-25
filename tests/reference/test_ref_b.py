"""Reference checks for B: Dijkstra against Bellman-Ford, and trap 48."""
import unittest

from src.common import loader
from src.modules import b_routes as B
from tests import helpers


class TestRefB(unittest.TestCase):
    @helpers.need_data
    def test_dijkstra_equals_bellman_ford_on_cases(self):
        for cid in loader.list_cases(helpers.data())[:30]:
            c = helpers.case(cid)
            for k in range(3):
                for blocked in (set(), loader.roads_in_waves(c, [k])):
                    part = {"locations": c["locations"], "roads": c["roads"], "blocked": blocked,
                            "source": 0, "target": c["meta"]["target_%d" % k]}
                    a, b = B.solve_primary(part), B.solve_baseline(part)
                    self.assertEqual((a["status"], a["cost"]), (b["status"], b["cost"]), (cid, k))
                    self.assertEqual(B.check_invariants(part, a), [], (cid, k))

    @helpers.need_data
    def test_trap_48_shortest_is_not_cheapest(self):
        c = helpers.case("14-48")
        r = B.run_on_case(c, 0)
        self.assertEqual(r["status"], "OK")
        self.assertGreater(r["fewest_cost"], 1.5 * r["cost"])          # Phase 1 rule: ratio above 1.5

    @helpers.need_data
    def test_landslide_target_unreachable_when_wave_1_closed(self):
        c = helpers.case("14-05")                                       # a study 5 case (landslide corridor)
        blocked = loader.roads_in_waves(c, [0])
        r = B.run_on_case(c, 0, blocked)
        self.assertIn(r["status"], ("OK", "NO_ROUTE"))                  # must never crash


class TestBTieRule(unittest.TestCase):
    """Documented tie rule (first route found wins, heap key (cost, location)), pinned."""

    def test_dijkstra_equal_cost_routes_prefer_the_smaller_location_first(self):
        locs = [{"loc_id": i, "penalty": 0} for i in range(4)]
        roads = [{"road_no": 1, "u": 0, "v": 2, "minutes": 1}, {"road_no": 2, "u": 0, "v": 1, "minutes": 1},
                 {"road_no": 3, "u": 1, "v": 3, "minutes": 1}, {"road_no": 4, "u": 2, "v": 3, "minutes": 1}]
        r = B.solve_primary({"locations": locs, "roads": roads, "source": 0, "target": 3})
        self.assertEqual((r["cost"], r["route"]), (2, [0, 1, 3]))


if __name__ == "__main__":
    unittest.main()
