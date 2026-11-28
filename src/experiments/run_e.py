"""Experiments for module E: KMP vs naive, edit distance, Huffman vs fixed code.
Run: python -m src.experiments.run_e
The experiments text_length, trap_log, edit_length, huffman_k and huffman_skew are the ones predicted in
prediction_log.md (entries E-1 to E-5). The four older ones (search_trap49, huffman_text, huffman_alphabet,
edit_distance) were run without a prediction and are reported as extra results.
The Huffman code lengths (not a time series) are written to results/e_code_lengths.csv."""
import csv
import os

from src.common import loader
from src.common.sorting import ordered
from src.experiments import harness
from src.modules import e_radio as E

LENGTHS = os.path.join("results", "e_code_lengths.csv")
LENGTH_COLS = ["experiment", "instance", "label", "symbols", "text_len", "huffman_bits", "fixed_bits",
               "huffman_pct_of_fixed", "top_symbol_pct"]


def length_row(experiment, instance, label, text):
    """Huffman length against the fixed code for one text (not timed)."""
    codes, hbits = E.huffman_codes(text)
    fbits, _ = E.fixed_code_length(text)
    freq = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    return {"experiment": experiment, "instance": instance, "label": label, "symbols": len(freq),
            "text_len": len(text), "huffman_bits": hbits, "fixed_bits": fbits,
            "huffman_pct_of_fixed": "%.1f" % (100.0 * hbits / fbits) if fbits else "",
            "top_symbol_pct": "%.1f" % (100.0 * max(freq.values()) / len(text)) if text else ""}


def write_lengths(rows):
    os.makedirs(os.path.dirname(LENGTHS), exist_ok=True)
    with open(LENGTHS, "w", newline="") as f:        # overwritten on every run, so a rerun never doubles rows
        w = csv.DictWriter(f, fieldnames=LENGTH_COLS)
        w.writeheader()
        w.writerows(rows)
    print("wrote", LENGTHS)


def main():
    args = harness.parse_args()
    data = harness.load_data(args.data)
    ids = loader.list_cases(data)
    trap = loader.get_case(data, ids[49])                       # near-miss trap
    text = loader.radio_text(trap)
    pattern = trap["radio_patterns"][0]["pattern"]
    q = 3 if args.quick else 5
    lengths = []
    pooled_text = harness.pooled(data)["radio_text"]
    first = loader.get_case(data, ids[20])                      # first case of the pooled slice
    pats = [r["pattern"] for r in first["radio_patterns"]]

    # E-1 text_length: ordinary log text, all the patterns of one ordinary case
    algs = {"KMP": lambda inst, ops: [E.kmp_search(inst, p, ops) for p in pats],
            "naive search": lambda inst, ops: [E.naive_search(inst, p, ops) for p in pats]}
    sizes = [n for n in harness.geometric(5000)[:q] if n <= len(pooled_text)]
    harness.run_experiment("E", "text_length", algs, sizes, lambda n: pooled_text[:n],
                           instance="ordinary log, %d patterns" % len(pats), out=args.out)

    # E-2 trap_log: the whole trap log, all its real patterns
    tpats = [r["pattern"] for r in trap["radio_patterns"]]
    algs = {"KMP": lambda inst, ops: [E.kmp_search(inst, p, ops) for p in tpats],
            "naive search": lambda inst, ops: [E.naive_search(inst, p, ops) for p in tpats]}
    harness.run_experiment("E", "trap_log", algs, [len(text)], lambda n: text,
                           instance="trap49, %d patterns" % len(tpats), out=args.out)

    # E-4 huffman_k: first 20000 symbols of the pooled log keeping only the k most frequent symbols
    base = pooled_text[:20000]
    freq = {}
    for ch in base:
        freq[ch] = freq.get(ch, 0) + 1
    rank = ordered(freq, key=lambda ch: (-freq[ch], ch))
    ks = [k for k in (4, 8, 16, 32, 38) if k <= len(rank)][:q]

    def top_k_text(k):
        keep = set(rank[:k])
        return "".join(ch for ch in base if ch in keep)

    algs = {"Huffman (own heap)": lambda inst, ops: E.huffman_codes(inst, ops),
            "fixed-length code": lambda inst, ops: E.fixed_code_length(inst)}
    harness.run_experiment("E", "huffman_k", algs, ks, top_k_text, instance="20000 symbols, top k kept", out=args.out)
    for k in ks:
        lengths.append(length_row("huffman_k", "20000 symbols, top k kept", "k=%d" % k, top_k_text(k)))

    # E-5 huffman_skew: whole real logs of study 6 (skewed) and study 3 (almost uniform)
    for study in (6, 3):
        for cid in ids:
            c = loader.get_case(data, cid)
            if c["meta"]["scenario"] == study:
                lengths.append(length_row("huffman_skew", "study %d" % study, cid, loader.radio_text(c)))
    write_lengths(lengths)
    for study in (6, 3):
        pct = [float(r["huffman_pct_of_fixed"]) for r in lengths
               if r["experiment"] == "huffman_skew" and r["instance"] == "study %d" % study]
        if pct:
            print("study %d: %d cases, Huffman is %.1f%% to %.1f%% of the fixed length (mean %.1f%%)" % (
                study, len(pct), min(pct), max(pct), sum(pct) / len(pct)))

    algs = {"KMP": lambda inst, ops: E.kmp_search(inst, pattern, ops),
            "naive search": lambda inst, ops: E.naive_search(inst, pattern, ops)}
    harness.run_experiment("E", "search_trap49", algs, harness.geometric(3000)[:q],
                           lambda n: text[:n], instance="trap49", out=args.out)

    algs = {"Huffman (own heap)": lambda inst, ops: E.huffman_codes(inst, ops),
            "fixed-length code": lambda inst, ops: E.fixed_code_length(inst)}
    harness.run_experiment("E", "huffman_text", algs, harness.geometric(2000)[:q],
                           lambda n: pooled_text[:n], out=args.out)
    # The heap work of Huffman depends on the number of DIFFERENT symbols, not on the text length (the
    # time above grows only because of the symbol count loop). So the alphabet is varied here as well.
    def alphabet_text(k):
        return "".join(chr(0x4E00 + i) * (1 + (i * 7919) % 13) for i in range(k))

    harness.run_experiment("E", "huffman_alphabet", {"Huffman (own heap)": lambda inst, ops: E.huffman_codes(inst, ops)},
                           harness.geometric(64)[:q], alphabet_text, instance="synthetic alphabet (no randomness)", out=args.out)

    big = max(data["radio_reports"].values(), key=lambda rows: len(rows[0]["report_a"]))[0]
    algs = {"edit distance DP": lambda inst, ops: E.edit_distance(inst[0], inst[1], ops)}
    # sizes must exist in the data: asking for more than the report holds would label a short input with a big n
    limit = min(len(big["report_a"]), len(big["report_b"]))
    sizes = [n for n in harness.geometric(max(1, limit // 16)) if n <= limit][:q]
    # E-3 edit_length: sizes 100, 200, 400, 800 and the longest real report
    elen = [n for n in (100, 200, 400, 800) if n < limit] + [limit]
    harness.run_experiment("E", "edit_length", algs, elen[:3] if args.quick else elen,
                           lambda n: (big["report_a"][:n], big["report_b"][:n]), instance="longest report",
                           out=args.out)
    harness.run_experiment("E", "edit_distance", algs, sizes,
                           lambda n: (big["report_a"][:n], big["report_b"][:n]), instance="longest report",
                           out=args.out)


if __name__ == "__main__":
    main()