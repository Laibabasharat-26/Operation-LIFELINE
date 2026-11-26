"""Reference checks for G, H, I: the tier S claims and brute force."""
import unittest
import random

from src.common import loader
from src.modules import g_chains as G, h_hard as H, i_nearest as I
from tests import helpers


class TestRefGHI(unittest.TestCase):
    @helpers.need_data
    def test_drum_claim_and_recursion(self):
        d = helpers.data()
        n = 0
        for cid in helpers.tier_s_ids():
            claim = d["claims"].get(cid)
            if not claim:
                continue
            part = G.part_from_case(helpers.case(cid))
            self.assertEqual(G.drum_dp(part["prices"], part["L"])[0], claim[0]["drum_opt"], cid)
            rec = G.drum_recursion(part["prices"], part["L"], limit=14)
            if rec is not None:
                self.assertEqual(rec, claim[0]["drum_opt"], cid)
            n += 1
        self.assertGreater(n, 0)

    @helpers.need_data
    def test_chain_dp_against_recursion_on_small_chains(self):
        for cid in helpers.tier_s_ids():
            part = G.part_from_case(helpers.case(cid))
            rec = G.chain_recursion(part["dims"], limit=9)
            if rec is not None:
                self.assertEqual(G.chain_dp(part["dims"])[0], rec, cid)

    @helpers.need_data
    def test_tour_and_cover_claims(self):
        d = helpers.data()
        for cid in helpers.tier_s_ids():
            claim = d["claims"].get(cid)
            if not claim:
                continue
            part = H.part_from_case(helpers.case(cid))
            r = H.solve_primary(part)
            self.assertEqual(r["tour_length"], claim[0]["tour_opt"], cid)
            self.assertEqual(len(r["cover"]), claim[0]["cover_min"], cid)
            self.assertEqual(H.check_invariants(part, r), [], cid)

    @helpers.need_data
    def test_planted_safety_and_rations_are_found(self):
        for cid in helpers.tier_s_ids():
            c = helpers.case(cid)
            part = H.part_from_case(c)
            r = H.solve_primary(part)
            self.assertIsNotNone(r["safety"], cid)           # Phase 1 planted a satisfying assignment
            self.assertIsNotNone(r["rations"], cid)          # and a ration selection
            b = H.solve_baseline(part)
            self.assertEqual(b["safety"] is None, r["safety"] is None, cid)

    @helpers.need_data
    def test_closest_pair_and_karatsuba_on_cases(self):
        for cid in loader.list_cases(helpers.data())[:25]:
            part = I.part_from_case(helpers.case(cid))
            r = I.solve_primary(part)
            self.assertEqual(I.check_invariants(part, r), [], cid)
            self.assertEqual(r["product"], I.solve_baseline(part)["product"], cid)


class TestVertexCoverIsComplete(unittest.TestCase):
    def test_branching_finds_a_minimum_cover_and_proves_k_minus_1_impossible(self):
        rng = random.Random(14)
        for _ in range(250):
            n = rng.randint(5, 9)
            edges = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.35]
            if not edges:
                continue
            nodes = sorted({x for e in edges for x in e})
            opt = next(k for k in range(len(nodes) + 1) if H.cover_brute(edges, nodes, k) is not None)
            cover = H.vertex_cover_branch(edges, opt)
            self.assertIsNotNone(cover, (edges, opt))
            self.assertTrue(H.covers_all(edges, cover))
            self.assertLessEqual(len(cover), opt)
            if opt > 0:
                self.assertIsNone(H.vertex_cover_branch(edges, opt - 1), (edges, opt))


class TestClosestPairTies(unittest.TestCase):
    def test_divide_and_conquer_equals_brute_force_on_tie_heavy_inputs(self):
        rng = random.Random(14)
        for _ in range(300):
            sites = [{"site_no": i, "x": rng.randint(0, 6), "y": rng.randint(0, 6)}
                     for i in range(rng.randint(2, 14))]
            self.assertEqual(I.closest_dc(sites), I.closest_brute(sites), sites)

    def test_equal_distances_agree_with_brute_force(self):
        # two pairs at the same distance: (5,3) and (1,2); brute force defines the tie rule
        sites = [{"site_no": 5, "x": 0, "y": 0}, {"site_no": 3, "x": 1, "y": 0},
                 {"site_no": 1, "x": 10, "y": 0}, {"site_no": 2, "x": 11, "y": 0}]
        self.assertEqual(I.closest_dc(sites), I.closest_brute(sites))


class TestGTieRule(unittest.TestCase):
    """Documented tie rule, pinned so a change is noticed."""

    def test_chain_dp_smaller_split_wins_a_tie(self):
        self.assertEqual(G.chain_dp([5, 5, 5, 5])[1], "(A1(A2A3))")


if __name__ == "__main__":
    unittest.main()
