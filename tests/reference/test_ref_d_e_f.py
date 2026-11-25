"""Reference checks for D, E, F against the Phase 1 data."""
import unittest
import random

from src.common import loader
from src.modules import d_queue as D, e_radio as E, f_network as F
from tests import helpers


class TestRefDEF(unittest.TestCase):
    @helpers.need_data
    def test_heap_equals_scan_on_cases(self):
        for cid in loader.list_cases(helpers.data())[:25]:
            c = helpers.case(cid)
            part = {"alarms": c["incidents"]}
            a, b = D.solve_primary(part), D.solve_baseline(part)
            self.assertEqual(a["order"], b["order"], cid)
            self.assertEqual(D.check_invariants(part, a), [], cid)

    @helpers.need_data
    def test_pattern_counts_match_the_data(self):
        for cid in loader.list_cases(helpers.data())[:50]:
            c = helpers.case(cid)
            text = loader.radio_text(c)
            for p in c["radio_patterns"]:
                self.assertEqual(len(E.kmp_search(text, p["pattern"])), p["count"], (cid, p["pattern"]))

    @helpers.need_data
    def test_edit_distance_within_bound_and_script_works(self):
        for cid in loader.list_cases(helpers.data()):
            c = helpers.case(cid)
            if not c["radio_reports"]:
                continue
            a, b = c["radio_reports"][0]["report_a"], c["radio_reports"][0]["report_b"]
            d, s = E.edit_distance(a, b)
            self.assertLessEqual(d, c["meta"]["edit_bound"], cid)
            self.assertEqual(E.apply_script(a, s), b, cid)

    @helpers.need_data
    def test_huffman_never_longer_than_fixed(self):
        for cid in loader.list_cases(helpers.data())[:30]:
            text = loader.radio_text(helpers.case(cid))
            if text:
                codes, total = E.huffman_codes(text)
                self.assertLessEqual(total, E.fixed_code_length(text)[0], cid)

    @helpers.need_data
    def test_trap_49_kmp_much_cheaper_than_naive(self):
        from src.common.counters import Ops
        c = helpers.case("14-49")
        text = loader.radio_text(c)
        p = [x["pattern"] for x in c["radio_patterns"] if len(x["pattern"]) >= 20][0]   # a trap pattern
        k, n = Ops(), Ops()
        self.assertEqual(E.kmp_search(text, p, k), E.naive_search(text, p, n))
        self.assertLess(k.get("char_comparisons") * 3, n.get("char_comparisons"))

    @helpers.need_data
    def test_kruskal_equals_prim_on_cases(self):
        for cid in loader.list_cases(helpers.data())[:40]:
            c = helpers.case(cid)
            for k in range(3):
                part = {"locations": c["locations"], "roads": c["roads"], "blocked": loader.roads_in_waves(c, [k])}
                a, b = F.solve_primary(part), F.solve_baseline(part)
                self.assertEqual(a["total_cable"], b["total_cable"], (cid, k))
                self.assertEqual(F.check_invariants(part, a), [], (cid, k))


class TestKmp(unittest.TestCase):
    def failure_by_definition(self, p):
        """fail[i] = length of the longest proper prefix of p[:i+1] that is also its suffix."""
        out = []
        for i in range(len(p)):
            s = p[:i + 1]
            out.append(next(k for k in range(len(s) - 1, -1, -1) if s[:k] == s[len(s) - k:]) if len(s) > 1 else 0)
        return out

    def test_failure_table_matches_the_definition(self):
        rng = random.Random(14)
        for p in ["bbabbbb", "aabaaab", "abababab", "aaaa", "abcabd"] + [
                "".join(rng.choice("ab") for _ in range(rng.randint(1, 12))) for _ in range(400)]:
            self.assertEqual(list(E.failure_table(p)), self.failure_by_definition(p), p)

    def test_kmp_equals_naive_on_binary_strings(self):
        rng = random.Random(14)
        for _ in range(1500):
            p = "".join(rng.choice("ab") for _ in range(rng.randint(1, 8)))
            t = "".join(rng.choice("ab") for _ in range(rng.randint(0, 40)))
            self.assertEqual(E.kmp_search(t, p), E.naive_search(t, p), (p, t))


if __name__ == "__main__":
    unittest.main()
