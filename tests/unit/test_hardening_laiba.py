"""Bad or extreme input must give a clear result (None, empty, a status string), never a crash
(plan, rule 7). Each case here crashed in the first version of the code."""
import unittest

from src.modules import g_chains as G, h_hard as H, i_nearest as I


class TestNeverCrashGHI(unittest.TestCase):
    def test_h_empty_rule_means_unsatisfiable(self):
        self.assertIsNone(H.dpll([[]], 3))
        self.assertIsNone(H.dpll([[1, 2, 3], []], 3))

    def test_h_long_pure_literal_chain_does_not_overflow_the_stack(self):
        rules = [[i, i + 1, i + 2] for i in range(1, 1500)]
        a = H.dpll(rules, 1501)
        self.assertTrue(H.rules_satisfied(rules, a))

    def test_g_deep_bracketing_needs_no_recursion(self):
        import sys
        dims = [5] * 301                                   # equal dims: ties make a 300-deep bracketing
        old = sys.getrecursionlimit()
        sys.setrecursionlimit(120)                         # the old recursive code needed more than this
        try:
            cost, text = G.chain_dp(dims)
            self.assertEqual(G.cost_of_bracketing(dims, text), cost)
        finally:
            sys.setrecursionlimit(old)
        long = [10, 1] + [10, 1] * 700                     # 1401 matrices, left to right, no DP needed
        left = G.chain_left_to_right(long)
        self.assertEqual(G.cost_of_bracketing(long, left[1]), left[0])

    def test_i_non_digit_number_is_invalid(self):
        for bad in ("12a", "", "-5", None):
            self.assertEqual(I.solve_primary({"x": bad, "y": "5"})["status"], "INVALID")
            self.assertEqual(I.solve_baseline({"x": "5", "y": bad})["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
