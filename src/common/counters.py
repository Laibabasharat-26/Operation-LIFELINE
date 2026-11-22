"""Operation counters. Every algorithm takes ops=None and counts if given."""


class Ops:
    def __init__(self):
        self.counts = {}

    def add(self, name, k=1):
        self.counts[name] = self.counts.get(name, 0) + k

    def get(self, name):
        return self.counts.get(name, 0)

    def total(self):
        return sum(self.counts.values())

    def __repr__(self):
        return "Ops(%r)" % self.counts


def count(ops, name, k=1):
    """Helper so algorithms can write count(ops, 'x') without an if."""
    if ops is not None:
        ops.add(name, k)
