import csv
import os
import tempfile
import unittest

from src.common import loader
from tests import helpers


class TestLoader(unittest.TestCase):
    @helpers.need_data
    def test_cases_and_tiers(self):
        d = helpers.data()
        ids = loader.list_cases(d)
        self.assertEqual(len(ids), len(d["cases"]))
        s = loader.list_cases(d, "S")
        self.assertTrue(all(d["cases"][i][0]["tier"] == "S" for i in s))

    @helpers.need_data
    def test_sample_positions(self):
        d = helpers.data()
        s_ids = loader.list_cases(d, "S")
        self.assertEqual(loader.sample(d, "S", 3, seed=14), s_ids[0::7][:3])      # 14 % 7 == 0
        self.assertEqual(loader.sample(d, "S", 3, seed=15), s_ids[1::7][:3])

    @helpers.need_data
    def test_get_case_has_all_sheets_and_types(self):
        c = helpers.case(loader.list_cases(helpers.data())[0])
        for key in ("crates", "locations", "roads", "waves", "windows", "incidents", "sites", "meta"):
            self.assertIn(key, c)
        self.assertIsInstance(c["crates"][0]["weight"], int)
        self.assertIsInstance(c["radio_patterns"][0]["pattern"], str)

    @helpers.need_data
    def test_wave_helpers(self):
        c = helpers.case(loader.list_cases(helpers.data())[0])
        waves = loader.wave_list(c)
        self.assertTrue(waves)
        w0 = loader.roads_in_waves(c, [0])
        self.assertEqual(w0, {w["road_no"] for w in c["waves"] if w["wave_no"] == waves[0]})
        self.assertEqual(loader.roads_in_waves(c, [len(waves)]), w0)              # wave i means i mod count
        self.assertTrue(w0 <= loader.all_wave_roads(c))

    @helpers.need_data
    def test_unknown_case_gives_empty_case(self):
        c = loader.get_case(helpers.data(), "no-such-case")
        self.assertEqual(c["meta"], {})
        self.assertEqual(c["crates"], [])

    def test_master_csv_reader(self):
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, "cases.csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["case_id", "tier", "capacity"])
                w.writerow(["x-00", "S", "30"])
            with open(os.path.join(folder, "radio_log.csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["case_id", "part", "text"])
                w.writerow(["x-00", "1", "12345"])               # digits only: must stay text
            d = loader.load_master_csv(folder)
            self.assertEqual(d["cases"]["x-00"][0]["capacity"], 30)
            self.assertEqual(loader.radio_text(loader.get_case(d, "x-00")), "12345")


if __name__ == "__main__":
    unittest.main()
