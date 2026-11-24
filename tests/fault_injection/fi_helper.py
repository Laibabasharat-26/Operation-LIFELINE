"""Helpers for fault-injection tests: build a broken copy (a mutant) of a module in memory and
run the normal unit tests against it. The suite must FAIL on the mutant."""
import io
import types
import unittest


def make_mutant(path, old, new):
    with open(path, encoding="utf-8") as f:
        src = f.read()
    if src.count(old) < 1:
        raise AssertionError("fault injection text not found in %s: %r" % (path, old))
    mutant = types.ModuleType("mutant")
    exec(compile(src.replace(old, new, 1), "<mutant of %s>" % path, "exec"), mutant.__dict__)
    return mutant


def run_suite_on(test_module, attribute, mutant):
    """Replace the module under test inside the test module, run its tests, return the number of
    failures + errors. The original is put back afterwards."""
    original = getattr(test_module, attribute)
    setattr(test_module, attribute, mutant)
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(test_module)
        result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
        return len(result.failures) + len(result.errors)
    finally:
        setattr(test_module, attribute, original)
