"""Module E: radio logs.
Phrase search: KMP (primary), naive scan (baseline). Positions are 0-based, overlaps included.
Report comparison: edit distance DP with an edit script.
Compact transmission: Huffman code (primary) against a fixed-length code (baseline)."""
from src.common.counters import count
from src.common.min_heap import MinHeap
from src.common.validation import is_prefix_free
from src.common.sorting import ordered


# ---------- phrase search ----------
def failure_table(p, ops=None):
    fail = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k > 0 and p[i] != p[k]:
            count(ops, "char_comparisons")
            k = fail[k - 1]
        count(ops, "char_comparisons")
        if p[i] == p[k]:
            k += 1
        fail[i] = k
        count(ops, "table_entries")
    return fail


def kmp_search(text, p, ops=None):
    if not p:
        return []
    fail = failure_table(p, ops)
    found, k = [], 0
    for i in range(len(text)):
        while k > 0 and text[i] != p[k]:
            count(ops, "char_comparisons")
            k = fail[k - 1]
        count(ops, "char_comparisons")
        if text[i] == p[k]:
            k += 1
        if k == len(p):
            found.append(i - len(p) + 1)
            k = fail[k - 1]
    return found


def naive_search(text, p, ops=None):
    if not p:
        return []
    found = []
    for i in range(len(text) - len(p) + 1):
        j = 0
        while j < len(p):
            count(ops, "char_comparisons")
            if text[i + j] != p[j]:
                break
            j += 1
        if j == len(p):
            found.append(i)
    return found


# ---------- edit distance ----------
def edit_distance(a, b, ops=None):
    """Returns (distance, script). Script items: ("sub", i, ch), ("ins", i, ch), ("del", i)
    where i is the position in a. Traceback prefers: match/replace, then delete, then insert."""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            best = D[i - 1][j - 1] + cost
            if D[i - 1][j] + 1 < best:
                best = D[i - 1][j] + 1
            if D[i][j - 1] + 1 < best:
                best = D[i][j - 1] + 1
            D[i][j] = best
        count(ops, "table_cells", m)
    script = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            if a[i - 1] != b[j - 1]:
                script.append(("sub", i - 1, b[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and D[i][j] == D[i - 1][j] + 1:
            script.append(("del", i - 1))
            i -= 1
        else:
            script.append(("ins", i, b[j - 1]))
            j -= 1
    script.reverse()
    return D[n][m], script


def apply_script(a, script):
    """Apply the script (positions refer to the original string a) and return the new string."""
    out = []
    pos = 0
    ins_at = {}
    sub_at = {}
    del_at = set()
    for op in script:
        if op[0] == "ins":
            ins_at.setdefault(op[1], []).append(op[2])
        elif op[0] == "sub":
            sub_at[op[1]] = op[2]
        else:
            del_at.add(op[1])
    for pos in range(len(a) + 1):
        out.extend(ins_at.get(pos, []))
        if pos == len(a):
            break
        if pos in del_at:
            continue
        out.append(sub_at.get(pos, a[pos]))
    return "".join(out)


# ---------- Huffman ----------
def huffman_codes(text, ops=None):
    freq = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    if not freq:
        return {}, 0
    if len(freq) == 1:
        sym = next(iter(freq))
        return {sym: "0"}, freq[sym]
    heap = MinHeap(ops)
    nodes = {}
    next_id = 0
    for sym in ordered(freq):                       # sorted: deterministic
        nodes[next_id] = sym
        heap.push((freq[sym], next_id))
        next_id += 1
    while len(heap) > 1:
        f1, a = heap.pop()
        f2, b = heap.pop()
        nodes[next_id] = (a, b)
        heap.push((f1 + f2, next_id))
        next_id += 1
    _, root = heap.pop()
    codes = {}
    stack = [(root, "")]
    while stack:
        node, code = stack.pop()
        item = nodes[node]
        if isinstance(item, tuple):
            stack.append((item[0], code + "0"))
            stack.append((item[1], code + "1"))
        else:
            codes[item] = code
    return codes, sum(freq[s] * len(c) for s, c in codes.items())


def fixed_code_length(text):
    """Baseline: every symbol gets the same number of bits."""
    k = len(set(text))
    bits = 1
    while (1 << bits) < k:
        bits += 1
    return bits * len(text), bits


def encode(text, codes):
    return "".join(codes[ch] for ch in text)


def decode(bits, codes):
    rev = {c: s for s, c in codes.items()}
    out, cur = [], ""
    for b in bits:
        cur += b
        if cur in rev:
            out.append(rev[cur])
            cur = ""
    return "".join(out)


# ---------- module interface ----------
def solve_primary(part, ops=None):
    text = part["text"]
    res = {"status": "OK", "matches": {}}
    for p in part.get("patterns", []):
        res["matches"][p] = kmp_search(text, p, ops)
    if "report_a" in part:
        dist, script = edit_distance(part["report_a"], part["report_b"], ops)
        res["edit_distance"], res["edit_script"] = dist, script
    codes, total = huffman_codes(text, ops)
    res["codes"], res["code_length"] = codes, total
    return res


def solve_baseline(part, ops=None):
    text = part["text"]
    res = {"status": "OK", "matches": {}}
    for p in part.get("patterns", []):
        res["matches"][p] = naive_search(text, p, ops)
    res["code_length"], res["bits"] = fixed_code_length(text)
    return res


def check_invariants(part, result):
    errors = []
    text = part["text"]
    for p, pos in result["matches"].items():
        for i in pos:
            if text[i:i + len(p)] != p:
                errors.append("wrong match of %r at %d" % (p, i))
    if "edit_script" in result:
        if apply_script(part["report_a"], result["edit_script"]) != part["report_b"]:
            errors.append("edit script does not turn report A into report B")
        if len(result["edit_script"]) != result["edit_distance"]:
            errors.append("script length differs from the distance")
    codes = result.get("codes")
    if codes is not None and text:
        if not is_prefix_free(codes):
            errors.append("code is not prefix-free")
        elif decode(encode(text, codes), codes) != text:
            errors.append("decoding does not give the text back")
    return errors


def run_on_case(case, ops=None):
    from src.common.loader import radio_text
    part = {"text": radio_text(case), "patterns": [r["pattern"] for r in case["radio_patterns"]]}
    if case["radio_reports"]:
        part["report_a"] = case["radio_reports"][0]["report_a"]
        part["report_b"] = case["radio_reports"][0]["report_b"]
    return solve_primary(part, ops)
