"""Rule checks on the source itself (plan, section 3, rule 4): the algorithms must not use the
library sort, heapq or bisect. Python's own versions may appear only in tests/reference and in
a clearly labelled check. These tests read the source text, so a slip is caught at once."""
import os
import re
import unittest

ROOTS = ["src/modules", "src/common", "src/campaign"]
BANNED = [(re.compile(r"\bsorted\("), "sorted()"), (re.compile(r"\.sort\("), ".sort()"),
          (re.compile(r"\bimport heapq\b|\bfrom heapq\b"), "heapq"),
          (re.compile(r"\bimport bisect\b|\bfrom bisect\b|\bbisect\."), "bisect")]
# the one allowed exception: D's output CHECK replays the queue with heapq (documented in the README)
ALLOWED = {("src/modules/d_queue.py", "heapq")}


def sources():
    for root in ROOTS:
        for name in os.listdir(root):
            if name.endswith(".py"):
                yield os.path.join(root, name).replace("\\", "/")


class TestNoLibraryCore(unittest.TestCase):
    def test_no_library_sort_heap_or_bisect_in_src(self):
        found = []
        for path in sources():
            with open(path, encoding="utf-8") as f:
                for no, line in enumerate(f, 1):
                    code = line.split("#")[0]
                    for rx, label in BANNED:
                        if rx.search(code) and (path, label) not in ALLOWED:
                            found.append("%s:%d uses %s" % (path, no, label))
        self.assertEqual(found, [], "\n".join(found))

    def test_random_always_takes_a_seed(self):
        with open("src/common/synth_graph.py", encoding="utf-8") as f:
            text = f.read()
        self.assertNotRegex(text, r"random\.(random|randint|choice|shuffle|sample)\(")
        self.assertIn("random.Random(", text)


if __name__ == "__main__":
    unittest.main()
