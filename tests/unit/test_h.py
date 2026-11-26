import unittest
from src.modules import h_hard as H


class TestH(unittest.TestCase):
    def test_dpll_satisfiable(self):
        rules = [[1, 2, 3], [-1, 2, 3], [1, -2, 3], [-3, 1, 2]]
        a = H.dpll(rules, 3)
        self.assertIsNotNone(a)
        self.assertTrue(H.rules_satisfied(rules, a))

    def test_dpll_unsatisfiable(self):
        rules = [[1, 1, 1], [-1, -1, -1]]
        self.assertIsNone(H.dpll(rules, 1))
        self.assertIsNone(H.sat_brute_force(rules, 1))

    def test_dpll_all_eight_clauses_on_three_vars_is_unsat(self):
        rules = [[a * 1, b * 2, c * 3] for a in (1, -1) for b in (1, -1) for c in (1, -1)]
        self.assertIsNone(H.dpll(rules, 3))

    def test_dpll_matches_brute_force_random(self):
        import random
        rng = random.Random(1)
        for _ in range(60):
            n = 6
            rules = [[rng.choice([-1, 1]) * rng.randint(1, n) for _ in range(3)] for _ in range(rng.randint(5, 30))]
            d = H.dpll(rules, n)
            b = H.sat_brute_force(rules, n)
            self.assertEqual(d is None, b is None)
            if d is not None:
                self.assertTrue(H.rules_satisfied(rules, d))

    def test_no_rules(self):
        self.assertEqual(H.dpll([], 3), {1: 0, 2: 0, 3: 0})

    def test_subset_sum(self):
        vals = [3, 34, 4, 12, 5, 2]
        pick = H.subset_sum_dp(vals, 9)
        self.assertEqual(sum(vals[i] for i in pick), 9)
        self.assertIsNone(H.subset_sum_dp(vals, 30 + 100))
        self.assertEqual(H.subset_sum_dp(vals, 0), [])
        self.assertIsNone(H.subset_sum_dp([5], 3))

    def test_subset_sum_matches_brute_force(self):
        vals = [7, 11, 13, 17, 19]
        for t in range(0, 70):
            d, b = H.subset_sum_dp(vals, t), H.subset_sum_brute(vals, t)
            self.assertEqual(d is None, b is None, t)

    def test_held_karp_square(self):
        sites = {0: (0, 0), 1: (10, 0), 2: (10, 10), 3: (0, 10)}
        length, tour = H.held_karp(sites)
        self.assertEqual(length, 40)
        self.assertEqual(sorted(tour), [0, 1, 2, 3])

    def test_held_karp_vs_heuristic(self):
        sites = {i: ((i * 37) % 100, (i * 91) % 100) for i in range(8)}
        exact = H.held_karp(sites)[0]
        self.assertLessEqual(exact, H.tour_heuristic(sites)[0])

    def test_held_karp_too_many_sites(self):
        self.assertIsNone(H.held_karp({i: (i, i * i % 7) for i in range(20)}))

    def test_cover(self):
        edges = [(1, 2), (2, 3), (3, 4), (4, 1)]               # a square: needs 2 nodes
        c = H.vertex_cover_branch(edges, 2)
        self.assertTrue(H.covers_all(edges, c) and len(c) <= 2)
        self.assertIsNone(H.vertex_cover_branch(edges, 1))

    def test_cover_budget(self):
        edges = [(i, i + 1) for i in range(1, 60)]
        self.assertEqual(H.vertex_cover_branch(edges, 30, budget=3), "BUDGET")

    def test_cover_matches_brute_force(self):
        edges = [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (5, 6)]
        for k in range(0, 5):
            b = H.cover_brute(edges, [1, 2, 3, 4, 5, 6], k)
            d = H.vertex_cover_branch(edges, k)
            self.assertEqual(b is None, d is None, k)

    def test_greedy_and_lower_bound(self):
        edges = [(1, 2), (2, 3), (3, 4)]
        self.assertTrue(H.covers_all(edges, H.cover_greedy(edges)))
        self.assertLessEqual(H.matching_lower_bound(edges), 2)

    def test_invariants(self):
        part = {"rules": [[1, 1, 1]], "n_vars": 1, "ration_values": [5, 5], "target": 10,
                "edges": [(1, 2)], "k": 1, "sites": {0: (0, 0), 1: (1, 1)}}
        self.assertEqual(H.check_invariants(part, H.solve_primary(part)), [])
        self.assertTrue(H.check_invariants(part, {"safety": {1: 0}}))
        self.assertTrue(H.check_invariants(part, {"rations": [0]}))


if __name__ == "__main__":
    unittest.main()
