"""Union-find with path compression and union by rank."""
from src.common.counters import count


class UnionFind:
    def __init__(self, n, ops=None):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.ops = ops

    def find(self, x):
        root = x
        while self.parent[root] != root:
            count(self.ops, "find_steps")
            root = self.parent[root]
        while self.parent[x] != root:       # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        count(self.ops, "unions")
        return True
