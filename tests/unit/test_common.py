"""Tests for the shared parts: sorting, pooling, validation, synthetic graph."""
import random
import unittest

from src.common import pooling, synth_graph, validation
from src.common.counters import Ops
from src.common.sorting import merge_sort


class TestSorting(unittest.TestCase):
    def test_sorted_reverse_and_random(self):
        rng = random.Random(1)
        for data in ([], [1], list(range(100)), list(range(100, 0, -1)), [rng.randint(0, 20) for _ in range(300)]):
            self.assertEqual(merge_sort(data), sorted(data))

    def test_stable(self):
        items = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(merge_sort(items, key=lambda x: x[0]), [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_less_function(self):
        self.assertEqual(merge_sort([3, 1, 2], less=lambda a, b: a > b), [3, 2, 1])

    def test_counts(self):
        ops = Ops()
        merge_sort(list(range(50, 0, -1)), ops=ops)
        self.assertGreater(ops.get("comparisons"), 0)
        self.assertGreater(ops.get("moves"), 0)

    def test_sorted_input_stays_n_log_n(self):
        ops = Ops()
        merge_sort(list(range(4096)), ops=ops)
        self.assertLess(ops.get("comparisons"), 4096 * 13)


class TestPooling(unittest.TestCase):
    def make(self, k):
        return {"meta": {}, "crates": [{"crate_id": 1, "weight": 2, "value": 3}],
                "windows": [{"window_id": 1, "start": 10, "finish": 20, "value": 1}],
                "incidents": [{"alarm_id": 1, "tick": 0, "priority": 5}, {"alarm_id": 2, "tick": 4, "priority": 6}],
                "sites": [{"site_no": 0, "x": 5, "y": 6}], "pipeline_dims": [],
                "radio_log": [{"part": 1, "text": "abc"}], "radio_reports": [{"report_a": "x", "report_b": "y"}]}

    def test_pool_rules(self):
        p = pooling.pool_cases([self.make(0), self.make(1), self.make(2)])
        self.assertEqual([c["crate_id"] for c in p["crates"]], [1, 2, 3])
        self.assertEqual([w["start"] for w in p["windows"]], [10, 1450, 2890])
        self.assertEqual([a["tick"] for a in p["incidents"]], [0, 4, 5, 9, 10, 14])
        self.assertEqual([a["alarm_id"] for a in p["incidents"]], [1, 2, 3, 4, 5, 6])
        self.assertEqual([(s["x"], s["y"]) for s in p["sites"]], [(5, 6), (1005, 6), (2005, 6)])
        self.assertEqual(p["radio_text"], "abc_abc_abc")

    def test_pool_does_not_change_input(self):
        c = self.make(0)
        pooling.pool_cases([c, c])
        self.assertEqual(c["windows"][0]["start"], 10)


class TestValidationAndGraph(unittest.TestCase):
    def test_check_case_catches_problems(self):
        case = {"locations": [{"loc_id": 0}, {"loc_id": 0}], "roads": [{"road_no": 1, "u": 0, "v": 9, "minutes": 0}],
                "crates": [{"crate_id": 1, "weight": 0}], "windows": [{"window_id": 1, "start": 5, "finish": 2}]}
        errs = validation.check_case(case)
        self.assertGreaterEqual(len(errs), 5)

    def test_prefix_free(self):
        self.assertTrue(validation.is_prefix_free({"a": "0", "b": "10", "c": "11"}))
        self.assertFalse(validation.is_prefix_free({"a": "0", "b": "01"}))

    def test_permutation_and_tour(self):
        self.assertTrue(validation.is_permutation([2, 0, 1], 3))
        self.assertFalse(validation.is_permutation([0, 0, 1], 3))
        self.assertEqual(validation.tour_length([0, 1], {0: (0, 0), 1: (3, 4)}), 14)

    def test_synthetic_graph_connected_and_deterministic(self):
        locs, roads = synth_graph.make_graph(300, seed=14)
        self.assertEqual(synth_graph.make_graph(300, seed=14)[1], roads)
        seen, stack = {0}, [0]
        adj = {}
        for r in roads:
            adj.setdefault(r["u"], []).append(r["v"])
            adj.setdefault(r["v"], []).append(r["u"])
        while stack:
            for v in adj.get(stack.pop(), []):
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        self.assertEqual(len(seen), 300)
        self.assertTrue(all(1 <= r["minutes"] <= 60 for r in roads))
        self.assertTrue(all(l["penalty"] in (0, 1, 2, 4, 6) for l in locs))


if __name__ == "__main__":
    unittest.main()
