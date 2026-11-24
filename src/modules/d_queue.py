"""Module D: emergency queue.
One alarm is released per tick, the most urgent among the alarms present.
Urgency: priority descending, then tick ascending, then alarm_id ascending.
Primary: binary heap (our own). Baseline: linear scan of a list."""
from src.common.counters import count
from src.common.min_heap import MinHeap
from src.common.sorting import merge_sort, ordered


def _key(a):
    return (-a["priority"], a["tick"], a["alarm_id"])


def _arrivals(alarms, ops=None):
    return merge_sort(alarms, key=lambda a: (a["tick"], a["alarm_id"]), ops=ops)


def solve_primary(part, ops=None):
    arrivals = _arrivals(part["alarms"], ops)
    heap = MinHeap(ops)
    released = []                        # (alarm_id, release_tick)
    i, n = 0, len(arrivals)
    now = arrivals[0]["tick"] if n else 0
    max_backlog = 0
    while i < n or len(heap):
        if not len(heap) and i < n and arrivals[i]["tick"] > now:
            now = arrivals[i]["tick"]            # empty queue: jump to the next arrival
        while i < n and arrivals[i]["tick"] <= now:
            heap.push(_key(arrivals[i]))
            i += 1
        if len(heap) > max_backlog:
            max_backlog = len(heap)
        _, _, alarm_id = heap.pop()
        released.append((alarm_id, now))
        now += 1
    return _result(part, released, max_backlog)


def solve_baseline(part, ops=None):
    arrivals = _arrivals(part["alarms"], ops)
    waiting = []
    released = []
    i, n = 0, len(arrivals)
    now = arrivals[0]["tick"] if n else 0
    max_backlog = 0
    while i < n or waiting:
        if not waiting and i < n and arrivals[i]["tick"] > now:
            now = arrivals[i]["tick"]
        while i < n and arrivals[i]["tick"] <= now:
            waiting.append(_key(arrivals[i]))
            i += 1
        if len(waiting) > max_backlog:
            max_backlog = len(waiting)
        best = 0
        for j in range(1, len(waiting)):          # scan the whole list
            count(ops, "comparisons")
            if waiting[j] < waiting[best]:
                best = j
        count(ops, "shifts", len(waiting) - best - 1)   # removing from a list shifts the tail
        _, _, alarm_id = waiting.pop(best)
        released.append((alarm_id, now))
        now += 1
    return _result(part, released, max_backlog)


def _result(part, released, max_backlog):
    tick_of = {a["alarm_id"]: a["tick"] for a in part["alarms"]}
    waits = [t - tick_of[a] for a, t in released]
    return {"status": "OK" if released else "EMPTY", "order": [a for a, _ in released],
            "released": released, "max_backlog": max_backlog,
            "mean_wait": (sum(waits) / len(waits)) if waits else 0.0,
            "max_wait": max(waits) if waits else 0}


def check_invariants(part, result):
    errors = []
    ids = {a["alarm_id"]: a for a in part["alarms"]}
    order = result["order"]
    if ordered(order) != ordered(ids):
        errors.append("not every alarm is released exactly once")
        return errors
    ticks = [t for _, t in result["released"]]
    if len(set(ticks)) != len(ticks):
        errors.append("two alarms released in the same tick")
    for a, t in result["released"]:
        if t < ids[a]["tick"]:
            errors.append("alarm %s released before it arrived" % a)
    # urgency: replay with Python's heapq (library used only to CHECK, as the statement allows)
    import heapq
    arrivals = ordered(part["alarms"], key=lambda a: (a["tick"], a["alarm_id"]))
    heap, i, now, expected = [], 0, (arrivals[0]["tick"] if arrivals else 0), []
    while i < len(arrivals) or heap:
        if not heap and i < len(arrivals) and arrivals[i]["tick"] > now:
            now = arrivals[i]["tick"]
        while i < len(arrivals) and arrivals[i]["tick"] <= now:
            heapq.heappush(heap, _key(arrivals[i]))
            i += 1
        expected.append((heapq.heappop(heap)[2], now))
        now += 1
    if expected != result["released"]:
        errors.append("release order is not the urgency order")
    return errors


def run_on_case(case, extra_alarms=None, ops=None):
    alarms = [dict(a) for a in case["incidents"]]
    for e in extra_alarms or []:
        alarms.append(dict(e))
    return solve_primary({"alarms": alarms}, ops)
