"""The seven day rules themselves (project statement, campaign table), checked on a tiny hand-made
case so every expected number can be worked out by hand. The first version of the tests compared
primary with baseline only, so a wrong rule changed both runs equally and nothing failed."""
import copy
import unittest

from src.campaign import coordinator as K
from src.campaign.calendar import DAYS


def tiny_case():
    return {
        "meta": {"tier": "S", "scenario": 1, "capacity": 10, "target_0": 2, "target_1": 2, "target_2": 1},
        "locations": [{"loc_id": 0, "penalty": 0}, {"loc_id": 1, "penalty": 2}, {"loc_id": 2, "penalty": 0},
                      {"loc_id": 3, "penalty": 6}],
        "roads": [{"road_no": 1, "u": 0, "v": 1, "minutes": 3},
                  {"road_no": 2, "u": 1, "v": 2, "minutes": 5},
                  {"road_no": 3, "u": 2, "v": 3, "minutes": 1}],
        "waves": [{"road_no": 3, "wave_no": 1}, {"road_no": 2, "wave_no": 2}, {"road_no": 1, "wave_no": 3}],
        "crates": [{"crate_id": 1, "weight": 5, "value": 10, "cat": 0},
                   {"crate_id": 2, "weight": 5, "value": 10, "cat": 1},
                   {"crate_id": 3, "weight": 5, "value": 10, "cat": 2},
                   {"crate_id": 4, "weight": 5, "value": 10, "cat": 3}],
        "windows": [{"window_id": i, "start": 10 * i, "finish": 10 * i + 10, "value": 5} for i in range(1, 8)],
        "incidents": [{"alarm_id": 1, "tick": 0, "priority": 3}, {"alarm_id": 2, "tick": 1, "priority": 4}],
    }


class TestDayRules(unittest.TestCase):
    def test_storm_minutes_are_multiplied_by_1_5_and_rounded_up(self):
        f = K.road_minutes_fn(DAYS[1])
        self.assertEqual([f(m) for m in (1, 2, 3, 4, 5, 7, 60)], [2, 3, 5, 6, 8, 11, 90])
        for d in (0, 2, 3, 4, 5, 6):
            self.assertIsNone(K.road_minutes_fn(DAYS[d]))

    def test_dangerous_area_doubles_penalties_of_two_or_more(self):
        f = K.penalty_fn(DAYS[3])
        self.assertEqual([f(p) for p in (0, 1, 2, 4, 6)], [0, 1, 4, 8, 12])
        for d in (0, 1, 2, 4, 5, 6):
            self.assertIsNone(K.penalty_fn(DAYS[d]))

    def test_value_multipliers_by_category(self):
        case = tiny_case()
        want = {1: {4: 20},          # storm: tool crates (cat 3) x2
                2: {1: 20},          # food shortage: food crates (cat 0) x2
                4: {3: 30}}          # medical emergency: medicine crates (cat 2) x3
        for day in DAYS:
            values = {c["crate_id"]: c["value"] for c in K.day_crates(case, day)}
            expect = {1: 10, 2: 10, 3: 10, 4: 10}
            expect.update(want.get(day["day"] - 1, {}))
            self.assertEqual(values, expect, "day %d" % day["day"])
        self.assertEqual([c["value"] for c in case["crates"]], [10, 10, 10, 10])      # base case untouched

    def test_extra_alarms(self):
        case = tiny_case()
        for day in DAYS:
            alarms = K.day_alarms(case, day)
            extra = [a for a in alarms if a["alarm_id"] > 2]
            want = {2: [9], 5: [10]}.get(day["day"], [])
            self.assertEqual([a["priority"] for a in extra], want, "day %d" % day["day"])
            self.assertTrue(all(a["tick"] == 0 for a in extra))
            self.assertEqual(len({a["alarm_id"] for a in alarms}), len(alarms))

    def test_unavailable_windows(self):
        case = tiny_case()
        for day in DAYS:
            got = K.unavailable_windows(case, day)
            self.assertEqual(got, {w for w in range(1, 8) if (w + day["day"]) % 5 == 0}, "day %d" % day["day"])

    def test_blocked_roads_per_day(self):
        case = tiny_case()
        got = [K._blocked(case, d) for d in DAYS]
        # waves are 1, 2, 3 (3 of them): wave i means the i-th wave, i mod 3 ("wave 3" is the first again)
        self.assertEqual(got, [set(), {3}, {2}, {1}, {3}, {1, 2, 3}, {1, 2, 3}])


class TestDaysEndToEnd(unittest.TestCase):
    def test_route_costs_follow_the_rules(self):
        recs = K.run_campaign(tiny_case())
        # day 1: (3 + pen[1]=2) + (5 + pen[2]=0) = 10
        # day 2: storm, wave 0 closes road 3 (not needed): (ceil(4.5)=5 + 2) + (ceil(7.5)=8 + 0) = 15
        # day 3: target 1, wave 1 closes road 2 (not needed): 3 + 2 = 5
        # day 4: pen[1] 2 -> 4: (3 + 4) + 5 = 12, wave 2 closes road 1 -> no route at all
        self.assertEqual(recs[0]["route_cost"], 10)
        self.assertEqual(recs[1]["route_cost"], 15)
        self.assertEqual(recs[2]["route_cost"], 5)
        self.assertEqual(recs[3]["route_status"], "NO_ROUTE")
        self.assertEqual(recs[4]["route_status"], "OK")           # day 5: wave 3 mod 3 = first wave (road 3)
        self.assertEqual([r["route_status"] for r in recs[5:]], ["NO_ROUTE", "NO_ROUTE"])
        self.assertTrue(all(r["errors"] == [] for r in recs))

    def test_loading_values_on_loading_days(self):
        recs = K.run_campaign(tiny_case())
        # capacity 10 = two crates of weight 5. Base values are all 10 -> best load 20.
        self.assertEqual(recs[0]["load_value"], 20)
        self.assertEqual(recs[1]["load_value"], 30)      # day 2: the tool crate is worth 20
        self.assertEqual(recs[2]["load_value"], 30)      # day 3: the food crate is worth 20
        self.assertIsNone(recs[3]["load_value"])         # day 4: no route, so nothing is loaded
        self.assertEqual(recs[4]["load_value"], 40)      # day 5: the medicine crate is worth 30
        self.assertIsNone(recs[6]["load_value"])         # day 7: no loading at all

    def test_days_argument_plays_a_prefix(self):
        self.assertEqual([r["day"] for r in K.run_campaign(tiny_case(), days=3)], [1, 2, 3])
        self.assertEqual(K.run_campaign(tiny_case(), days=0), [])
        self.assertEqual(len(K.run_campaign(tiny_case(), days=99)), 7)


class TestValidationIsWired(unittest.TestCase):
    def test_duplicate_ids_stop_the_campaign_cleanly(self):
        case = tiny_case()
        case["locations"].append(copy.deepcopy(case["locations"][0]))
        recs = K.run_campaign(case)
        self.assertEqual(len(recs), 7)
        self.assertTrue(all(r["route_status"] == "INVALID_INPUT" for r in recs))
        self.assertIn("duplicate loc_id", recs[0]["errors"][0])

    def test_malformed_case_does_not_raise(self):
        recs = K.run_campaign({"meta": {}})
        self.assertTrue(all(r["route_status"] == "INVALID_INPUT" for r in recs))

    def test_range_problem_is_a_warning_and_the_run_goes_on(self):
        case = tiny_case()
        case["crates"].append({"crate_id": 9, "weight": 0, "value": 1, "cat": 1})
        recs = K.run_campaign(case)
        self.assertNotEqual(recs[0]["route_status"], "INVALID_INPUT")
        self.assertTrue(recs[0]["warnings"])


if __name__ == "__main__":
    unittest.main()
