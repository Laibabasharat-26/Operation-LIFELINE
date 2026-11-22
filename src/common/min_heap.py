"""Our own binary min-heap (we do not use heapq in the algorithms)."""
from src.common.counters import count


class MinHeap:
    def __init__(self, ops=None):
        self.a = []
        self.ops = ops

    def __len__(self):
        return len(self.a)

    def peek(self):
        return self.a[0]

    def push(self, item):
        a = self.a
        a.append(item)
        i = len(a) - 1
        count(self.ops, "queue_ops")
        while i > 0:
            p = (i - 1) // 2
            count(self.ops, "comparisons")
            if a[i] < a[p]:
                a[i], a[p] = a[p], a[i]
                count(self.ops, "moves", 2)
                i = p
            else:
                break

    def pop(self):
        a = self.a
        top = a[0]
        last = a.pop()
        count(self.ops, "queue_ops")
        if a:
            a[0] = last
            count(self.ops, "moves")
            i = 0
            n = len(a)
            while True:
                l = 2 * i + 1
                r = l + 1
                s = i
                if l < n:
                    count(self.ops, "comparisons")
                    if a[l] < a[s]:
                        s = l
                if r < n:
                    count(self.ops, "comparisons")
                    if a[r] < a[s]:
                        s = r
                if s == i:
                    break
                a[i], a[s] = a[s], a[i]
                count(self.ops, "moves", 2)
                i = s
        return top
