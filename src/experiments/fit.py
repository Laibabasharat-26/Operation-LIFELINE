"""Least-squares growth fits with a 95% confidence interval, R^2 and relative error.
Polynomial growth: fit log(time) against log(size) (slope = exponent).
Exponential growth: fit log(time) against size (base = exp(slope))."""
import math

# two-sided 95% critical values of Student's t, by degrees of freedom (n - 2 for a line through n points)
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306,
        9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120,
        17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064,
        25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042}
T975_TAIL = [(40, 2.021), (60, 2.000), (120, 1.980)]          # beyond 30: the value for the next row up


def t975(df):
    """Critical t for a 95% interval. Above 30 degrees of freedom the next-larger table row is used,
    so the interval is never narrower than it should be."""
    if df < 1:
        return float("nan")
    if df in T975:
        return T975[df]
    for limit, value in T975_TAIL:
        if df <= limit:
            return value
    return 1.960


def _check_points(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("sizes and times must have the same length")
    if len(set(xs)) < 2:
        raise ValueError("the sizes must not all be equal")


def _line(xs, ys):
    _check_points(xs, ys)
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    ss_res = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 1.0
    df = n - 2
    se = math.sqrt(ss_res / df / sxx) if df > 0 else float("nan")
    ci = t975(df) * se
    return slope, intercept, ci, r2


def fit_loglog(sizes, times):
    """Needs at least 5 points. Returns dict with slope, ci95, r2, predict(size)."""
    if len(sizes) < 5:
        raise ValueError("a growth claim needs at least 5 sizes")
    if min(sizes) <= 0 or min(times) <= 0:
        raise ValueError("sizes and times must be positive (a time of 0 means the timer was too coarse)")
    xs = [math.log(s) for s in sizes]
    ys = [math.log(t) for t in times]
    slope, intercept, ci, r2 = _line(xs, ys)
    return {"kind": "power", "slope": slope, "ci95": ci, "r2": r2,
            "predict": lambda s: math.exp(intercept + slope * math.log(s))}


def fit_semilog(sizes, times):
    if len(sizes) < 5:
        raise ValueError("a growth claim needs at least 5 sizes")
    if min(times) <= 0:
        raise ValueError("times must be positive (a time of 0 means the timer was too coarse)")
    ys = [math.log(t) for t in times]
    slope, intercept, ci, r2 = _line(list(sizes), ys)
    return {"kind": "exponential", "slope": slope, "base": math.exp(slope), "ci95": ci, "r2": r2,
            "predict": lambda s: math.exp(intercept + slope * s)}


def relative_error(predicted, measured):
    return abs(predicted - measured) / measured


def report(sizes, times, kind="power"):
    f = fit_loglog(sizes, times) if kind == "power" else fit_semilog(sizes, times)
    errs = [relative_error(f["predict"](s), t) for s, t in zip(sizes, times)]
    f["mean_rel_error"] = sum(errs) / len(errs)
    return f
