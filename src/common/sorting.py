"""Our own stable merge sort. It does not care about input order (trap 46 is sorted)."""
from src.common.counters import count


def merge_sort(items, key=None, less=None, ops=None):
    """Return a new sorted list.
    key(x)  -> a comparable value (tuples are fine), or
    less(a,b) -> True if a must come before b (use this for exact fractions).
    Counts key comparisons and element moves."""
    if less is None:
        if key is None:
            less = lambda a, b: a < b
        else:
            less = lambda a, b: key(a) < key(b)
    return _sort(list(items), less, ops)


def _sort(a, less, ops):
    n = len(a)
    if n <= 1:
        return a
    mid = n // 2
    left = _sort(a[:mid], less, ops)
    right = _sort(a[mid:], less, ops)
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        count(ops, "comparisons")
        if less(right[j], left[i]):     # take right only if strictly smaller -> stable
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
        count(ops, "moves")
    rest = left[i:] if i < len(left) else right[j:]
    out.extend(rest)
    count(ops, "moves", len(rest))
    return out


def ordered(items, key=None, ops=None):
    """Our replacement for the library sort: same result, built on merge_sort. Use it everywhere
    instead of the library sort."""
    return merge_sort(items, key=key, ops=ops)
