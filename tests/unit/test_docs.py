"""The README and CHANGES.md must match the files, the counters and the group data.
These checks catch a README that was written once and not updated when the code changed."""
import os
import re
import unittest

NOT_COMMITTED = ("results/", "data/master/cases.csv")      # produced by running the scripts or downloaded


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class TestReadme(unittest.TestCase):
    def setUp(self):
        self.readme = read("README.md")

    def test_has_every_required_section(self):
        for heading in ("## Setup", "## Data", "## Run", "## Layout", "## What we count",
                        "## Measurement method", "## Recommendation", "## Known limitations"):
            self.assertIn(heading, self.readme, heading)
        self.assertIn("AI assistance:", self.readme)
        self.assertIn("python -m src.campaign.cli --case", self.readme)

    def test_every_file_path_it_names_exists(self):
        missing = []
        for token in re.findall(r"`([^`\s]+)`", self.readme):
            if "/" not in token or "<" in token or "*" in token:
                continue
            if token.startswith(NOT_COMMITTED + ("python", "git", "memoshine")):
                continue
            if not os.path.exists(token.rstrip("/")):
                missing.append(token)
        self.assertEqual(missing, [])

    def test_every_module_file_has_a_row_in_the_problem_table(self):
        for name in sorted(os.listdir("src/modules")):
            m = re.match(r"([a-i])_\w+\.py$", name)
            if m:
                self.assertRegex(self.readme, r"\| %s [a-z]+ \|" % m.group(1).upper(), name)

    def test_every_counter_used_in_the_code_is_explained(self):
        used = set()
        for folder, _, names in os.walk("src"):
            for name in names:
                if name.endswith(".py"):
                    text = read(os.path.join(folder, name))
                    used |= set(re.findall(r'count\(ops, "(\w+)"', text))
                    used |= set(re.findall(r'ops\.add\("(\w+)"', text))
        section = self.readme.split("## What we count")[1].split("## Measurement method")[0]
        self.assertEqual(sorted(c for c in used if c not in section), [])


class TestGroupFiles(unittest.TestCase):
    def test_no_placeholder_is_left(self):
        for path in ("README.md", "CHANGES.md", "data/master/VERSION.txt"):
            text = read(path)
            for marker in ("[FILL", "(fill in", "(state which", "(paste", "(Write", "TODO"):
                self.assertNotIn(marker, text, "%s still contains %s" % (path, marker))

    def test_members_and_repository(self):
        members = read("members.txt")
        for name in ("Laiba", "Anamta", "Imtishal"):
            self.assertIn(name, members)
            self.assertIn(name, read("README.md"))
        self.assertIn("Group number: 14", members)
        self.assertTrue(read("repository.txt").strip().startswith("https://github.com/"))


if __name__ == "__main__":
    unittest.main()
