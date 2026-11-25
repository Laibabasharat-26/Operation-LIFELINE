"""Module G: chains and cuts.
Matrix chain: DP O(n^3) with a split table (primary); left-to-right order (baseline); plain recursion
over all bracketings for tiny chains (check).  A p-by-q times q-by-r product costs p*q*r.
Drum cutting: DP O(L^2) (primary); greedy by best price per length (rule of thumb) and plain
recursion O(2^L) for small L (check)."""
from src.common.counters import count
from src.common.sorting import ordered


# ---------- matrix chain ----------
def chain_dp(dims, ops=None):
    """dims has n+1 numbers for n matrices. Returns (cost, bracketing string)."""
    n = len(dims) - 1
    if n <= 0:
        return 0, ""
    if n == 1:
        return 0, "A1"
    cost = [[0] * (n + 1) for _ in range(n + 1)]
    split = [[0] * (n + 1) for _ in range(n + 1)]
    for length in range(2, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            best = None
            for k in range(i, j):
                c = cost[i][k] + cost[k + 1][j] + dims[i - 1] * dims[k] * dims[j]
                if best is None or c < best:       # on a tie the smaller k wins
                    best = c
                    split[i][j] = k
            cost[i][j] = best
            count(ops, "table_cells")
            count(ops, "splits_tried", j - i)

    # built with a stack, not recursion, so a chain of thousands of matrices cannot overflow
    out, stack = [], [(1, n)]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            out.append(item)
            continue
        i, j = item
        if i == j:
            out.append("A%d" % i)
            continue
        k = split[i][j]
        out.append("(")
        stack.append(")")
        stack.append((k + 1, j))
        stack.append((i, k))
    return cost[1][n], "".join(out)


def chain_left_to_right(dims, ops=None):
    total = 0
    for k in range(2, len(dims)):
        total += dims[0] * dims[k - 1] * dims[k]
        count(ops, "table_cells")
    names = "A1"
    for k in range(2, len(dims)):
        names = "(" + names + "A%d" % k + ")"
    return total, names


def chain_recursion(dims, ops=None, limit=12):
    n = len(dims) - 1
    if n > limit:
        return None

    def rec(i, j):
        count(ops, "calls")
        if i == j:
            return 0
        return min(rec(i, k) + rec(k + 1, j) + dims[i - 1] * dims[k] * dims[j] for k in range(i, j))

    return rec(1, n) if n >= 1 else 0


def cost_of_bracketing(dims, s):
    """Evaluate a bracketing string such as ((A1A2)A3). Used to check the DP answer.
    Uses a stack of (rows, columns, cost) triples, so it also works for very long chains."""
    stack = []
    pos = 0
    while pos < len(s):
        ch = s[pos]
        if ch == "(":
            pos += 1
        elif ch == ")":
            b = stack.pop()
            a = stack.pop()
            stack.append((a[0], b[1], a[2] + b[2] + a[0] * a[1] * b[1]))
            pos += 1
        else:                                          # 'A' followed by the matrix number
            pos += 1
            num = ""
            while pos < len(s) and s[pos].isdigit():
                num += s[pos]
                pos += 1
            k = int(num)
            stack.append((dims[k - 1], dims[k], 0))
    return stack[0][2] if stack else 0


# ---------- drum cutting ----------
def drum_dp(prices, L, ops=None):
    """prices: dict length -> price. Returns (best price, list of piece lengths)."""
    best = [0] * (L + 1)
    first = [0] * (L + 1)
    for length in range(1, L + 1):
        for piece in range(1, length + 1):
            if piece not in prices:
                continue
            cand = prices[piece] + best[length - piece]
            if cand > best[length]:
                best[length] = cand
                first[length] = piece
        count(ops, "table_cells")
        count(ops, "splits_tried", length)
    pieces, rest = [], L
    while rest > 0 and first[rest]:
        pieces.append(first[rest])
        rest -= first[rest]
    return best[L], pieces


def drum_greedy(prices, L, ops=None):
    """Rule of thumb: always cut the piece with the best price per length that still fits."""
    lengths = ordered(prices)
    pieces, rest, total = [], L, 0
    while rest > 0:
        best = None
        for p in lengths:
            count(ops, "table_cells")
            if p <= rest and (best is None or prices[p] * best > prices[best] * p):
                best = p
        if best is None:
            break
        pieces.append(best)
        rest -= best
        total += prices[best]
    return total, pieces


def drum_recursion(prices, L, ops=None, limit=22):
    if L > limit:
        return None

    def rec(r):
        count(ops, "calls")
        if r == 0:
            return 0
        return max([0] + [prices[p] + rec(r - p) for p in prices if p <= r])

    return rec(L)


# ---------- module interface ----------
def solve_primary(part, ops=None):
    res = {"status": "OK"}
    if "dims" in part:
        res["chain_cost"], res["bracketing"] = chain_dp(part["dims"], ops)
    if "prices" in part:
        res["drum_price"], res["pieces"] = drum_dp(part["prices"], part["L"], ops)
    return res


def solve_baseline(part, ops=None):
    res = {"status": "OK"}
    if "dims" in part:
        res["chain_cost"], res["bracketing"] = chain_left_to_right(part["dims"], ops)
    if "prices" in part:
        res["drum_price"], res["pieces"] = drum_greedy(part["prices"], part["L"], ops)
    return res


def check_invariants(part, result):
    errors = []
    if "bracketing" in result and result["bracketing"]:
        if cost_of_bracketing(part["dims"], result["bracketing"]) != result["chain_cost"]:
            errors.append("bracketing does not give the reported cost")
    if "pieces" in result:
        if sum(result["pieces"]) > part["L"]:
            errors.append("pieces are longer than the drum")
        if sum(part["prices"][p] for p in result["pieces"]) != result["drum_price"]:
            errors.append("pieces do not give the reported price")
    return errors


def part_from_case(case):
    dims = [r["dim"] for r in ordered(case["pipeline_dims"], key=lambda r: r["idx"])]
    prices = {r["length"]: r["price"] for r in case["drum_prices"]}
    return {"dims": dims, "prices": prices, "L": max(prices) if prices else 0}


def run_on_case(case, ops=None):
    return solve_primary(part_from_case(case), ops)
