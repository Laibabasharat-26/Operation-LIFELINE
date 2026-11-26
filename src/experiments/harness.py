"""Experiment harness: timing (one warm-up, then the median of 5 runs and the IQR), operation counts,
memory with tracemalloc, and the results.csv writer.
Timing excludes data loading: build the instance first, then pass a function that runs only the algorithm."""
import csv
import ctypes
import os
import signal
import threading
import time
import tracemalloc

from src.common.counters import Ops
from src.common.sorting import ordered
from src.common import loader, pooling

COLUMNS = ["module", "experiment", "algorithm", "instance", "size", "size2", "time_s", "time_iqr_s",
           "ops", "mem_bytes", "status", "note"]
DNF_SECONDS = 300
RESULTS = os.path.join("results", "results.csv")


def _quartile(sorted_vals, q):
    """Linear interpolation quartile of a sorted list."""
    pos = (len(sorted_vals) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


class DNFTimeout(BaseException):
    """Raised inside a run that goes over the time limit. It is a BaseException so that an
    'except Exception' inside an algorithm cannot swallow it."""


def call_with_limit(fn, seconds):
    """Run fn() and stop it with DNFTimeout after `seconds`. Uses a timer signal where the system has
    one (Linux, macOS); on Windows a timer thread raises the exception in the running thread."""
    if seconds is None:
        return fn()
    if hasattr(signal, "setitimer") and threading.current_thread() is threading.main_thread():
        def handler(signum, frame):
            raise DNFTimeout()
        old = signal.signal(signal.SIGALRM, handler)
        signal.setitimer(signal.ITIMER_REAL, seconds)
        try:
            return fn()
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
    thread_id = threading.get_ident()
    timer = threading.Timer(seconds, lambda: ctypes.pythonapi.PyThreadState_SetAsyncExc(
        ctypes.c_ulong(thread_id), ctypes.py_object(DNFTimeout)))
    timer.daemon = True
    timer.start()
    try:
        return fn()
    finally:
        timer.cancel()


def run_timed(fn, repeats=5, limit=DNF_SECONDS):
    """fn() runs the algorithm once. One warm-up (discarded), then `repeats` timed runs; returns
    (median, iqr, status). Any single run that goes over `limit` seconds is stopped and the result is DNF."""
    try:
        call_with_limit(fn, limit)                     # warm-up, discarded
        times = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            call_with_limit(fn, limit)
            times.append(time.perf_counter() - t0)
    except DNFTimeout:
        return None, None, "DNF"
    times = ordered(times)
    return _quartile(times, 0.5), _quartile(times, 0.75) - _quartile(times, 0.25), "OK"


def measure_memory(fn):
    """Peak extra memory (bytes) while fn runs, by tracemalloc."""
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def write_row(row, path=None):
    path = path or RESULTS
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new:
            w.writeheader()
        w.writerow({c: row.get(c, "") for c in COLUMNS})


def ops_note(ops):
    """The counters one by one, so the family of operations can be read from the note column."""
    return "ops: " + ", ".join("%s=%d" % (k, ops.counts[k]) for k in ordered(ops.counts))


def run_experiment(module, experiment, algorithms, sizes, build, instance="pooled", out=None,
                   size2=None, repeats=5, memory=True, limit=DNF_SECONDS):
    """algorithms: dict name -> fn(instance, ops). build(size) -> instance (not timed)."""
    stopped = set()
    for size in sizes:
        inst = build(size)
        for name, fn in algorithms.items():
            if name in stopped:
                write_row({"module": module, "experiment": experiment, "algorithm": name,
                           "instance": instance, "size": size, "size2": size2 or "", "status": "DNF",
                           "note": "an earlier size was DNF"}, out)
                continue
            med, iqr, status = run_timed(lambda: fn(inst, None), repeats, limit)
            if status == "DNF":
                stopped.add(name)
                write_row({"module": module, "experiment": experiment, "algorithm": name,
                           "instance": instance, "size": size, "size2": size2 or "",
                           "status": "DNF", "note": "a run went over %d s and was stopped" % limit}, out)
                print("%s %s n=%s: DNF" % (module, name, size))
                continue
            ops = Ops()
            fn(inst, ops)                              # one counted run (not timed)
            mem = measure_memory(lambda: fn(inst, None)) if memory else ""
            write_row({"module": module, "experiment": experiment, "algorithm": name,
                       "instance": instance, "size": size, "size2": size2 or "", "time_s": "%.6f" % med,
                       "time_iqr_s": "%.6f" % iqr, "ops": ops.total(), "mem_bytes": mem,
                       "status": "OK", "note": ops_note(ops)}, out)
            print("%s %-22s n=%-6s time=%.4fs ops=%d" % (module, name, size, med, ops.total()))


# ---------- helpers to build bigger instances from master data ----------
def load_data(path=None):
    return loader.load_auto(path)


def pooled(data, start=20, count=26):
    """Pool `count` consecutive master cases starting at list position `start`."""
    ids = loader.list_cases(data)[start:start + count]
    return pooling.pool_cases([loader.get_case(data, i) for i in ids])


def geometric(first, n=5, factor=2):
    return [first * factor ** i for i in range(n)]


def parse_args(default_out=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None)
    ap.add_argument("--out", default=default_out)
    ap.add_argument("--quick", action="store_true", help="smoke test only: 3 smallest sizes (not for real results)")
    return ap.parse_args()
