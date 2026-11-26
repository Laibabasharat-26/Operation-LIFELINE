"""Fault injection 1 (module G): the rod-cutting loop wrongly starts at piece length 2."""
import unittest

from src.modules import g_chains
from tests.fault_injection import fi_helper
from tests.unit import test_g

PATH = "src/modules/g_chains.py"
OLD = "for piece in range(1, length + 1):"
NEW = "for piece in range(2, length + 1):"


class TestFaultG(unittest.TestCase):
    def test_original_passes_the_check(self):
        test_g.check_rod_cutting(g_chains)

    def test_check_function_catches_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        with self.assertRaises(AssertionError):
            test_g.check_rod_cutting(mutant)

    def test_whole_unit_suite_fails_on_the_fault(self):
        mutant = fi_helper.make_mutant(PATH, OLD, NEW)
        self.assertGreater(fi_helper.run_suite_on(test_g, "G", mutant), 0)


if __name__ == "__main__":
    unittest.main()
