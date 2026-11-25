"""Tests for the own min-heap and union-find."""
import random
import unittest

from src.common.min_heap import MinHeap
from src.common.union_find import UnionFind


class TestHeap(unittest.TestCase):
    def test_pops_in_order(self):
        rng = random.Random(2)
        data = [rng.randint(0, 1000) for _ in range(500)]
        h = MinHeap()
        for x in data:
            h.push(x)
        self.assertEqual([h.pop() for _ in range(len(data))], sorted(data))

    def test_tuples_and_peek(self):
        h = MinHeap()
        for t in [(2, "b"), (1, "z"), (1, "a")]:
            h.push(t)
        self.assertEqual(h.peek(), (1, "a"))
        self.assertEqual(h.pop(), (1, "a"))
        self.assertEqual(len(h), 2)

    def test_empty_pop_raises(self):
        with self.assertRaises(IndexError):
            MinHeap().pop()


class TestUnionFind(unittest.TestCase):
    def test_union_find(self):
        uf = UnionFind(6)
        self.assertTrue(uf.union(0, 1))
        self.assertTrue(uf.union(1, 2))
        self.assertFalse(uf.union(0, 2))
        self.assertEqual(uf.find(0), uf.find(2))
        self.assertNotEqual(uf.find(0), uf.find(5))


if __name__ == "__main__":
    unittest.main()
