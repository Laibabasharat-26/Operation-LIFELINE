"""Fault injection 3 (module D): the tie rule is wrong (newer alarms before older ones, tick sign flipped)."""
import unittest

from src.modules import d_queue
from tests.fault_injection import fi_helper
from tests.unit import test_d

PATH = "src/modules/d_queue.py"
OLD = 'return (-a["priority"], a["tick"], a["alarm_id"])'
NEW = 'return (-a["priority"], -a["tick"], a["alarm_id"])'


class TestFaultD(unittest.TestCase):
    def test_original_passes_the_check(self):
        test_d.check_tie_rule(d_queue)

    def test_check_function_catches_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        with self.assertRaises(AssertionError):
            test_d.check_tie_rule(mutant)

    def test_whole_unit_suite_fails_on_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        self.assertGreater(fi_helper.run_suite_on(test_d, "D", mutant), 0)


if __name__ == "__main__":
    unittest.main()
