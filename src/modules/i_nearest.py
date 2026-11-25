"""Module I: nearest sites and checksums.
Closest pair: divide and conquer O(n log n) (primary), brute force O(n^2) (baseline).
Long product: Karatsuba (primary), schoolbook (baseline). Both work on lists of base-10000 limbs
so we never use Python's int * int inside the algorithm (int is used only to check).
Tie rule for the closest pair: smallest squared distance, then smaller (site_a, site_b), a < b.
The two long numbers (our reading of the statement, see CHANGES.md): X = the serials of the first
half of the crates (crate_id order), Y = the serials of the second half, 8 digits per serial."""
from src.common.counters import count
from src.common.sorting import merge_sort

BASE = 10000


# ---------- closest pair ----------
def _sq(a, b):
    return (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2


def _better(a, b, best):
    lo, hi = (a, b) if a["site_no"] < b["site_no"] else (b, a)
    cand = (_sq(a, b), lo["site_no"], hi["site_no"])
    return cand if best is None or cand < best else best


def closest_brute(sites, ops=None):
    best = None
    for i in range(len(sites)):
        for j in range(i + 1, len(sites)):
            count(ops, "distance_checks")
            best = _better(sites[i], sites[j], best)
    return best


def closest_dc(sites, ops=None):
    pts = merge_sort(sites, key=lambda s: (s["x"], s["y"], s["site_no"]), ops=ops)
    return _rec(pts, ops)


def _rec(pts, ops):
    n = len(pts)
    if n <= 3:
        return closest_brute(pts, ops)
    mid = n // 2
    midx = pts[mid]["x"]
    left = _rec(pts[:mid], ops)
    right = _rec(pts[mid:], ops)
    best = left if left <= right else right
    strip = [p for p in pts if (p["x"] - midx) ** 2 <= best[0]]
    strip = merge_sort(strip, key=lambda s: (s["y"], s["x"], s["site_no"]), ops=ops)
    for i in range(len(strip)):
        j = i + 1
        while j < len(strip) and (strip[j]["y"] - strip[i]["y"]) ** 2 <= best[0]:
            count(ops, "distance_checks")
            best = _better(strip[i], strip[j], best)
            j += 1
    return best


# ---------- long numbers (little-endian limbs, base 10000) ----------
def to_limbs(digits):
    digits = digits.lstrip("0") or "0"
    limbs = []
    end = len(digits)
    while end > 0:
        start = max(0, end - 4)
        limbs.append(int(digits[start:end]))
        end = start
    return limbs


def from_limbs(limbs):
    limbs = _trim(limbs)
    s = str(limbs[-1])
    for x in reversed(limbs[:-1]):
        s += "%04d" % x
    return s


def _trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a or [0]


def _add(a, b):
    out, carry = [], 0
    for i in range(max(len(a), len(b))):
        s = carry + (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        out.append(s % BASE)
        carry = s // BASE
    if carry:
        out.append(carry)
    return out


def _sub(a, b):
    """a - b, with a >= b."""
    out, borrow = [], 0
    for i in range(len(a)):
        s = a[i] - borrow - (b[i] if i < len(b) else 0)
        if s < 0:
            s += BASE
            borrow = 1
        else:
            borrow = 0
        out.append(s)
    return _trim(out)


def schoolbook(a, b, ops=None):
    out = [0] * (len(a) + len(b) + 1)
    for i in range(len(a)):
        carry = 0
        ai = a[i]
        for j in range(len(b)):
            cur = out[i + j] + ai * b[j] + carry
            out[i + j] = cur % BASE
            carry = cur // BASE
        count(ops, "limb_multiplications", len(b))
        k = i + len(b)
        while carry:
            cur = out[k] + carry
            out[k] = cur % BASE
            carry = cur // BASE
            k += 1
    return _trim(out)


def karatsuba(a, b, ops=None, cutoff=16):
    if len(a) <= cutoff or len(b) <= cutoff:
        return schoolbook(a, b, ops)
    half = max(len(a), len(b)) // 2
    a0, a1 = _trim(a[:half]), a[half:] or [0]
    b0, b1 = _trim(b[:half]), b[half:] or [0]
    z0 = karatsuba(a0, b0, ops, cutoff)
    z2 = karatsuba(a1, b1, ops, cutoff)
    z1 = _sub(_sub(karatsuba(_add(a0, a1), _add(b0, b1), ops, cutoff), z0), z2)
    out = [0] * (len(a) + len(b) + 2)
    for i, x in enumerate(z0):
        out[i] += x
    for i, x in enumerate(z1):
        out[i + half] += x
    for i, x in enumerate(z2):
        out[i + 2 * half] += x
    carry = 0
    for i in range(len(out)):
        cur = out[i] + carry
        out[i] = cur % BASE
        carry = cur // BASE
    return _trim(out)


def numbers_from_crates(crates):
    ordered = merge_sort(crates, key=lambda c: c["crate_id"])
    half = len(ordered) // 2
    x = "".join("%08d" % c["serial"] for c in ordered[:half]) or "0"
    y = "".join("%08d" % c["serial"] for c in ordered[half:]) or "0"
    return x, y


def digit_sum(s):
    return sum(ord(ch) - 48 for ch in s)


# ---------- module interface ----------
def _digits_ok(part):
    return all(isinstance(part.get(k), str) and part[k].isdigit() for k in ("x", "y"))


def solve_primary(part, ops=None):
    res = {"status": "OK"}
    if "x" in part and not _digits_ok(part):
        return {"status": "INVALID", "closest": None}           # not a number: report, do not crash
    if "sites" in part:
        if len(part["sites"]) < 2:
            res["closest"] = None
            res["status"] = "TOO_FEW_SITES"
        else:
            res["closest"] = closest_dc(part["sites"], ops)
    if "x" in part:
        res["product"] = from_limbs(karatsuba(to_limbs(part["x"]), to_limbs(part["y"]), ops))
        res["digits"] = len(res["product"])
        res["digit_sum"] = digit_sum(res["product"])
    return res


def solve_baseline(part, ops=None):
    res = {"status": "OK"}
    if "x" in part and not _digits_ok(part):
        return {"status": "INVALID", "closest": None}
    if "sites" in part:
        res["closest"] = closest_brute(part["sites"], ops) if len(part["sites"]) > 1 else None
    if "x" in part:
        res["product"] = from_limbs(schoolbook(to_limbs(part["x"]), to_limbs(part["y"]), ops))
        res["digits"] = len(res["product"])
        res["digit_sum"] = digit_sum(res["product"])
    return res


def check_invariants(part, result):
    import sys
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)           # Python limits int <-> str conversion by default
    errors = []
    if "x" in part and "product" in result:
        if int(result["product"]) != int(part["x"]) * int(part["y"]):      # int only to check
            errors.append("product is wrong")
    if "sites" in part and result.get("closest"):
        if result["closest"] != closest_brute(part["sites"]):
            errors.append("closest pair differs from brute force")
    return errors


def part_from_case(case):
    part = {"sites": case["sites"]}
    if case["crates"]:
        part["x"], part["y"] = numbers_from_crates(case["crates"])
    return part


def run_on_case(case, ops=None):
    return solve_primary(part_from_case(case), ops)
