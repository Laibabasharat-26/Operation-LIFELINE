import unittest
from src.modules import g_chains as G

CLRS_DIMS = [30, 35, 15, 5, 10, 20, 25]
CLRS_PRICES = {1: 1, 2: 5, 3: 8, 4: 9, 5: 10, 6: 17, 7: 17, 8: 20}


def check_rod_cutting(mod):
    price, pieces = mod.drum_dp(CLRS_PRICES, 8)
    assert price == 22, price
    assert sorted(pieces) == [2, 6], pieces
    assert mod.drum_dp({1: 2, 2: 3}, 3)[0] == 6, "three pieces of length 1"
    assert mod.drum_dp({1: 2, 2: 3}, 1)[0] == 2, "length 1 must be allowed"


class TestG(unittest.TestCase):
    def test_chain_known_answer(self):
        cost, br = G.chain_dp(CLRS_DIMS)
        self.assertEqual(cost, 15125)
        self.assertEqual(G.cost_of_bracketing(CLRS_DIMS, br), 15125)

    def test_chain_edges(self):
        self.assertEqual(G.chain_dp([5, 6]), (0, "A1"))
        self.assertEqual(G.chain_dp([5]), (0, ""))
        self.assertEqual(G.chain_dp([2, 3, 4])[0], 24)

    def test_left_to_right_never_better(self):
        self.assertGreaterEqual(G.chain_left_to_right(CLRS_DIMS)[0], G.chain_dp(CLRS_DIMS)[0])

    def test_chain_recursion_matches(self):
        self.assertEqual(G.chain_recursion(CLRS_DIMS), 15125)
        self.assertIsNone(G.chain_recursion(list(range(2, 40))))

    def test_rod_cutting(self):
        check_rod_cutting(G)

    def test_drum_recursion_matches(self):
        self.assertEqual(G.drum_recursion(CLRS_PRICES, 8), 22)

    def test_drum_greedy_can_lose(self):
        prices = {2: 3, 3: 5}                                # best ratio is the 3-piece
        self.assertEqual(G.drum_dp(prices, 4)[0], 6)         # 2 + 2
        self.assertEqual(G.drum_greedy(prices, 4)[0], 5)     # 3, then 1 is left over

    def test_drum_missing_piece_lengths(self):
        self.assertEqual(G.drum_dp({3: 9}, 5)[0], 9)         # only one piece of 3 fits, 2 left over

    def test_invariants(self):
        part = {"dims": CLRS_DIMS, "prices": CLRS_PRICES, "L": 8}
        r = G.solve_primary(part)
        self.assertEqual(G.check_invariants(part, r), [])
        self.assertTrue(G.check_invariants(part, {"chain_cost": 1, "bracketing": "((A1A2)A3)"}))


if __name__ == "__main__":
    unittest.main()
