"""The master CSVs may come from Excel (UTF-8 with a BOM, Windows line ends). The loader must read them."""
import csv
import os
import tempfile
import unittest

from src.common import loader


class TestMasterCsvQuirks(unittest.TestCase):
    def write(self, folder, name, rows, encoding, newline):
        with open(os.path.join(folder, name), "w", newline=newline, encoding=encoding) as f:
            csv.writer(f, lineterminator="\r\n" if newline == "" else "\n").writerows(rows)

    def test_bom_and_windows_line_ends(self):
        with tempfile.TemporaryDirectory() as folder:
            self.write(folder, "cases.csv", [["case_id", "tier", "capacity"], ["14-00", "S", "30"]], "utf-8-sig", "")
            self.write(folder, "crates.csv", [["case_id", "crate_id", "weight", "value", "cat"], ["14-00", "1", "4", "9", "2"]],
                       "utf-8-sig", "")
            d = loader.load_master_csv(folder)
            self.assertEqual(list(d["cases"]), ["14-00"])
            c = loader.get_case(d, "14-00")
            self.assertEqual(c["crates"][0]["weight"], 4)
            self.assertEqual(c["meta"]["capacity"], 30)

    def test_plain_utf8_still_works(self):
        with tempfile.TemporaryDirectory() as folder:
            self.write(folder, "cases.csv", [["case_id", "tier"], ["14-01", "M"]], "utf-8", "")
            self.assertEqual(list(loader.load_master_csv(folder)["cases"]), ["14-01"])


if __name__ == "__main__":
    unittest.main()
