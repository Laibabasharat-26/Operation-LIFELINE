"""Integration tests: the seven-day campaign on five cases (tier S, M, L and a trap)."""
import unittest

from src.campaign import coordinator
from src.campaign.calendar import DAYS
from src.common import loader
from tests import helpers


def chosen_ids():
    ids = loader.list_cases(helpers.data())
    return [ids[4], ids[14], ids[24], ids[44], ids[47]]       # S, S, M, L, trap 47


class TestCampaign(unittest.TestCase):
    @helpers.need_data
    def test_seven_days_all_invariants_hold(self):
        for cid in chosen_ids():
            recs = coordinator.run_campaign(helpers.case(cid))
            self.assertEqual(len(recs), 7)
            for r in recs:
                self.assertEqual(r["errors"], [], (cid, r["day"]))

    @helpers.need_data
    def test_calendar_is_applied(self):
        c = helpers.case(loader.list_cases(helpers.data())[4])
        recs = coordinator.run_campaign(c)
        self.assertEqual(recs[0]["blocked_roads"], 0)
        self.assertGreater(recs[5]["blocked_roads"], 0)
        self.assertEqual(recs[5]["blocked_roads"], recs[6]["blocked_roads"])       # days 6 and 7: all waves
        self.assertIsNone(recs[6]["load_value"])                                    # day 7: no loading
        self.assertEqual(recs[1]["alarms"], len(c["incidents"]) + 1)                # day 2: one extra alarm
        self.assertEqual(recs[4]["alarms"], len(c["incidents"]) + 1)                # day 5: one extra alarm
        self.assertEqual(recs[0]["alarms"], len(c["incidents"]))

    @helpers.need_data
    def test_windows_unavailable_rule(self):
        c = helpers.case(loader.list_cases(helpers.data())[4])
        recs = coordinator.run_campaign(c)
        for r in recs:
            want = sum(1 for w in c["windows"] if (w["window_id"] + r["day"]) % 5 == 0)
            self.assertEqual(r["windows_unavailable"], want)

    @helpers.need_data
    def test_unreachable_target_skips_the_trip_and_loads_nothing(self):
        found = False
        for cid in loader.list_cases(helpers.data())[:50]:
            for r in coordinator.run_campaign(helpers.case(cid)):
                if r["route_status"] == "NO_ROUTE":
                    found = True
                    self.assertIsNone(r["load_value"], (cid, r["day"]))
                    self.assertIsNone(r["route_cost"])
                    self.assertEqual(r["errors"], [])
            if found:
                break
        self.assertTrue(found, "expected at least one skipped trip in the data")

    @helpers.need_data
    def test_difficult_scenario_trap_47_baseline_loads_less(self):
        c = helpers.case("14-47")
        p = coordinator.run_campaign(c)
        b = coordinator.run_campaign(c, use_baseline=True)
        loaded = [(x["load_value"], y["load_value"]) for x, y in zip(p, b) if x["load_value"] is not None]
        self.assertTrue(loaded)
        self.assertTrue(all(pv >= bv for pv, bv in loaded))
        self.assertTrue(any(pv > bv for pv, bv in loaded), "greedy should lose somewhere on trap 47")

    @helpers.need_data
    def test_primary_never_worse_than_baseline(self):
        for cid in chosen_ids():
            c = helpers.case(cid)
            p, b = coordinator.run_campaign(c), coordinator.run_campaign(c, use_baseline=True)
            for x, y in zip(p, b):
                self.assertEqual(x["route_cost"], y["route_cost"])
                self.assertGreaterEqual(x["windows_value"], y["windows_value"], (cid, x["day"]))
                if x["load_value"] is not None:
                    self.assertGreaterEqual(x["load_value"], y["load_value"], (cid, x["day"]))

    def test_calendar_data_matches_the_statement(self):
        self.assertEqual([d["target"] for d in DAYS], [0, 1, 2, 0, 1, 2, 0])
        self.assertEqual([d["wave"] for d in DAYS], [None, 0, 1, 2, 3, "ALL", "ALL"])
        self.assertFalse(DAYS[6]["loading"])


if __name__ == "__main__":
    unittest.main()
