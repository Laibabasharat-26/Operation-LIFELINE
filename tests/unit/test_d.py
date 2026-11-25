import unittest
from src.modules import d_queue as D


def al(i, t, p):
    return {"alarm_id": i, "tick": t, "priority": p}


def check_tie_rule(mod):
    """Same priority: older alarm (smaller tick) first; same tick too: lower alarm_id first."""
    part = {"alarms": [al(7, 0, 5), al(3, 0, 5), al(5, 0, 5)]}
    assert mod.solve_primary(part)["order"] == [3, 5, 7], mod.solve_primary(part)["order"]
    assert mod.solve_baseline(part)["order"] == [3, 5, 7]
    part = {"alarms": [al(1, 0, 5), al(2, 0, 5), al(3, 1, 5)]}      # tick 1: alarm 2 is older than 3
    assert mod.solve_primary(part)["order"] == [1, 2, 3], mod.solve_primary(part)["order"]


class TestD(unittest.TestCase):
    def test_tie_rule(self):
        check_tie_rule(D)

    def test_priority_first(self):
        part = {"alarms": [al(1, 0, 3), al(2, 0, 9), al(3, 0, 5)]}
        self.assertEqual(D.solve_primary(part)["order"], [2, 3, 1])

    def test_older_alarm_wins_same_priority(self):
        part = {"alarms": [al(1, 0, 5), al(2, 0, 5), al(3, 1, 5), al(4, 1, 9)]}
        # tick 0: release 1; tick 1: 4 (priority 9); tick 2: 2 (older than 3); tick 3: 3
        self.assertEqual(D.solve_primary(part)["order"], [1, 4, 2, 3])

    def test_empty_queue(self):
        r = D.solve_primary({"alarms": []})
        self.assertEqual((r["status"], r["order"]), ("EMPTY", []))
        self.assertEqual(D.solve_baseline({"alarms": []})["status"], "EMPTY")

    def test_gap_between_arrivals(self):
        part = {"alarms": [al(1, 0, 5), al(2, 100, 5)]}
        r = D.solve_primary(part)
        self.assertEqual(r["released"], [(1, 0), (2, 100)])

    def test_one_per_tick(self):
        part = {"alarms": [al(i, 0, 5) for i in range(1, 6)]}
        r = D.solve_primary(part)
        self.assertEqual([t for _, t in r["released"]], [0, 1, 2, 3, 4])
        self.assertEqual(r["max_backlog"], 5)

    def test_heap_equals_scan(self):
        part = {"alarms": [al(i, i // 3, (i * 7) % 10 + 1) for i in range(1, 60)]}
        self.assertEqual(D.solve_primary(part)["order"], D.solve_baseline(part)["order"])

    def test_invariants(self):
        part = {"alarms": [al(1, 0, 5), al(2, 0, 9)]}
        self.assertEqual(D.check_invariants(part, D.solve_primary(part)), [])
        bad = {"order": [1, 2], "released": [(1, 0), (2, 1)]}
        self.assertTrue(D.check_invariants(part, bad))

    def test_extra_alarm_from_campaign(self):
        case = {"incidents": [al(1, 0, 5), al(2, 0, 6)]}
        r = D.run_on_case(case, extra_alarms=[al(3, 0, 10)])
        self.assertEqual(r["order"][0], 3)


if __name__ == "__main__":
    unittest.main()
