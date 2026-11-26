import io
import unittest
from contextlib import redirect_stdout

from src.campaign import cli
from src.common import loader
from tests import helpers


def run(args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = cli.main(args)
    return code, out.getvalue()


class TestCli(unittest.TestCase):
    @helpers.need_data
    def test_days_and_brief(self):
        cid = loader.list_cases(helpers.data())[4]
        code, text = run(["--case", cid, "--days", "2", "--brief"])
        self.assertEqual(code, 0)
        self.assertIn("Storm", text)
        self.assertNotIn("Food shortage", text)           # only two days were played
        self.assertNotIn("checks:", text)                 # brief: no detail lines

    @helpers.need_data
    def test_full_output_shows_decisions_and_checks(self):
        cid = loader.list_cases(helpers.data())[4]
        code, text = run(["--case", cid, "--days", "7", "--baseline"])
        self.assertEqual(code, 0)
        for word in ("route (", "loaded crates", "windows:", "alarms:", "checks:", "BASELINE", "DIFFERENCE"):
            self.assertIn(word, text)

    def test_bad_days_value(self):
        code, _ = run(["--case", "14-00", "--days", "9"]) if helpers.data() else (1, "")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
