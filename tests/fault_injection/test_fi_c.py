"""Fault injection 2 (module C): touching windows are wrongly treated as clashing (>= became >)."""
import unittest

from src.modules import c_scheduling
from tests.fault_injection import fi_helper
from tests.unit import test_c

PATH = "src/modules/c_scheduling.py"
OLD = 'if last is None or w["start"] >= last:'
NEW = 'if last is None or w["start"] > last:'


class TestFaultC(unittest.TestCase):
    def test_original_passes_the_check(self):
        test_c.check_touching_is_compatible(c_scheduling)

    def test_check_function_catches_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        with self.assertRaises(AssertionError):
            test_c.check_touching_is_compatible(mutant)

    def test_whole_unit_suite_fails_on_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        self.assertGreater(fi_helper.run_suite_on(test_c, "C", mutant), 0)


if __name__ == "__main__":
    unittest.main()
