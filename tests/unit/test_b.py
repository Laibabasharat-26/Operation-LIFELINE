import unittest
from src.modules import b_routes as B

LOCS = [{"loc_id": i, "type": "J", "penalty": p} for i, p in enumerate([0, 0, 0, 5])]
# 0-1 (1 min), 1-3 (1 min) is the short way but 3 has penalty 5; 0-2 (2), 2-3 (2) is the long way
ROADS = [{"road_no": 0, "u": 0, "v": 1, "minutes": 1}, {"road_no": 1, "u": 1, "v": 3, "minutes": 1},
         {"road_no": 2, "u": 0, "v": 2, "minutes": 2}, {"road_no": 3, "u": 2, "v": 3, "minutes": 2}]


def part(blocked=None, target=3):
    return {"locations": LOCS, "roads": ROADS, "blocked": blocked or set(), "source": 0, "target": target}


def check_cheapest_not_fewest(mod):
    # trap-48 idea: a long cheap detour beats a short expensive road
    locs = [{"loc_id": i, "type": "J", "penalty": 0} for i in range(5)]
    roads = [{"road_no": 0, "u": 0, "v": 4, "minutes": 100},
             {"road_no": 1, "u": 0, "v": 1, "minutes": 1}, {"road_no": 2, "u": 1, "v": 2, "minutes": 1},
             {"road_no": 3, "u": 2, "v": 3, "minutes": 1}, {"road_no": 4, "u": 3, "v": 4, "minutes": 1}]
    r = mod.solve_primary({"locations": locs, "roads": roads, "blocked": set(), "source": 0, "target": 4})
    assert r["cost"] == 4 and r["route"] == [0, 1, 2, 3, 4], r["route"]
    assert r["fewest_route"] == [0, 4] and r["fewest_cost"] == 100


class TestB(unittest.TestCase):
    def test_cost_value(self):
        self.assertEqual(B.solve_primary(part())["cost"], 7)
        self.assertEqual(B.solve_baseline(part())["cost"], 7)

    def test_directed_costs_differ(self):
        # going 3 -> 1 costs 1 + penalty(1) = 1, going 1 -> 3 costs 1 + 5
        adj = B.build_adjacency(LOCS, ROADS)
        self.assertEqual([c for v, c, _ in adj[1] if v == 3], [6])
        self.assertEqual([c for v, c, _ in adj[3] if v == 1], [1])

    def test_blocked_road_changes_route(self):
        r = B.solve_primary(part(blocked={1}))
        self.assertEqual((r["cost"], r["route"]), (9, [0, 2, 3]))

    def test_unreachable(self):
        r = B.solve_primary(part(blocked={1, 3}))
        self.assertEqual((r["status"], r["cost"], r["route"]), ("NO_ROUTE", None, []))
        self.assertEqual(B.solve_baseline(part(blocked={1, 3}))["status"], "NO_ROUTE")

    def test_source_is_target(self):
        r = B.solve_primary(part(target=0))
        self.assertEqual((r["cost"], r["route"]), (0, [0]))

    def test_cheapest_not_fewest(self):
        check_cheapest_not_fewest(B)

    def test_invariants(self):
        p = part()
        self.assertEqual(B.check_invariants(p, B.solve_primary(p)), [])
        bad = {"status": "OK", "route": [0, 3], "cost": 1}
        self.assertTrue(B.check_invariants(p, bad))

    def test_bfs_visits_neighbours_in_id_order(self):
        adj = B.build_adjacency(LOCS, ROADS)
        parent, level = B.bfs(adj, 0)
        self.assertEqual(B.path_from(parent, 3), [0, 1, 3])  # 1 is discovered before 2


if __name__ == "__main__":
    unittest.main()
