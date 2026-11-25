import unittest
from src.modules import e_radio as E
from src.common.validation import is_prefix_free


class TestE(unittest.TestCase):
    def test_overlaps_included(self):
        self.assertEqual(E.kmp_search("aaaa", "aa"), [0, 1, 2])
        self.assertEqual(E.naive_search("aaaa", "aa"), [0, 1, 2])

    def test_no_match_and_empty_pattern(self):
        self.assertEqual(E.kmp_search("abc", "x"), [])
        self.assertEqual(E.kmp_search("abc", ""), [])
        self.assertEqual(E.kmp_search("", "a"), [])

    def test_pattern_longer_than_text(self):
        self.assertEqual(E.kmp_search("ab", "abc"), [])
        self.assertEqual(E.naive_search("ab", "abc"), [])

    def test_kmp_equals_naive_on_repetitive_text(self):
        text = "A" * 200 + "B" + "A" * 50
        for p in ("AAAB", "AAAAAAAAB", "AB", "BA"):
            self.assertEqual(E.kmp_search(text, p), E.naive_search(text, p))

    def test_kmp_fewer_comparisons_on_near_miss(self):
        from src.common.counters import Ops
        text, p = "A" * 2000, "A" * 50 + "B"
        k, n = Ops(), Ops()
        E.kmp_search(text, p, k)
        E.naive_search(text, p, n)
        self.assertLess(k.get("char_comparisons") * 10, n.get("char_comparisons"))

    def test_edit_distance_known(self):
        d, script = E.edit_distance("kitten", "sitting")
        self.assertEqual(d, 3)
        self.assertEqual(E.apply_script("kitten", script), "sitting")

    def test_edit_distance_edges(self):
        self.assertEqual(E.edit_distance("", "abc")[0], 3)
        self.assertEqual(E.edit_distance("abc", "")[0], 3)
        self.assertEqual(E.edit_distance("same", "same"), (0, []))

    def test_edit_script_round_trip_many(self):
        pairs = [("84MS_WRLKK", "Z4MS_WRLK"), ("abcdef", "azced"), ("a", "b"), ("ab", "ba")]
        for a, b in pairs:
            d, s = E.edit_distance(a, b)
            self.assertEqual(len(s), d)
            self.assertEqual(E.apply_script(a, s), b)

    def test_huffman_prefix_free_and_round_trip(self):
        text = "aaaabbbccd"
        codes, total = E.huffman_codes(text)
        self.assertTrue(is_prefix_free(codes))
        self.assertEqual(E.decode(E.encode(text, codes), codes), text)
        self.assertEqual(total, len(E.encode(text, codes)))
        self.assertEqual(total, 19)              # a:1 bit, b:2, c:3, d:3 -> 4+6+6+3 = 19

    def test_huffman_beats_fixed_on_skewed(self):
        text = "a" * 100 + "bcd"
        self.assertLess(E.huffman_codes(text)[1], E.fixed_code_length(text)[0])

    def test_huffman_single_symbol_and_empty(self):
        self.assertEqual(E.huffman_codes("aaaa"), ({"a": "0"}, 4))
        self.assertEqual(E.huffman_codes(""), ({}, 0))

    def test_invariants_catch_bad_match(self):
        part = {"text": "abc", "patterns": ["b"]}
        self.assertTrue(E.check_invariants(part, {"matches": {"b": [0]}}))


if __name__ == "__main__":
    unittest.main()
