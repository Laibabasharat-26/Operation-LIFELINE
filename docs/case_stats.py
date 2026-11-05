
from collections import defaultdict, deque
from fractions import Fraction
from openpyxl import load_workbook

wb = load_workbook("cases.xlsx", read_only=True)
S = {n: [list(r) for r in wb[n].iter_rows(values_only=True)][1:] for n in wb.sheetnames}


def by_case(name):
    d = defaultdict(list)
    for r in S[name]:
        d[r[0]].append(r)
    return d


crates, locs, roads = by_case("crates"), by_case("locations"), by_case("roads")
waves, wins, alarms = by_case("waves"), by_case("windows"), by_case("incidents")
log, pats = by_case("radio_log"), by_case("radio_patterns")

NAMES = {
    1: "Delta Flood",
    2: "Mountain Earthquake",
    3: "Coastal Cyclone",
    4: "Urban Flash Flood",
    5: "Landslide Corridor",
    6: "Outbreak Camp"
}


def rng(values, fmt="{:.2f}"):
    values = list(values)
    return fmt.format(min(values)) + " to " + fmt.format(max(values))


print("PER CASE STUDY (cases 0 to 45)\n")

for study in range(1, 7):
    ids = [c[0] for c in S["cases"] if c[4] == study and c[2] <= 45]

    print(f"Study {study}, {NAMES[study]}: {len(ids)} cases ({', '.join(i[-2:] for i in ids)})")

    print("  locations V:", rng((len(locs[i]) for i in ids), "{}"),
          "| roads E:", rng((len(roads[i]) for i in ids), "{}"))

    print("  average degree 2E/V:", rng((2 * len(roads[i]) / len(locs[i]) for i in ids)))

    print("  share of locations with penalty >= 2:",
          rng((sum(1 for l in locs[i] if l[3] >= 2) / len(locs[i]) for i in ids), "{:.0%}"))

    print("  share of shelters:",
          rng((sum(1 for l in locs[i] if l[2] == "S") / len(locs[i]) for i in ids), "{:.0%}"))

    print("  closure waves:",
          rng((len({w[1] for w in waves[i]}) for i in ids), "{}"),
          "| closed roads per case:",
          rng((len(waves[i]) for i in ids), "{}"))

    for label, cats in (
        ("food+water (cat 0,1)", (0, 1)),
        ("medicine+tool (cat 2,3)", (2, 3)),
        ("rare (cat 4)", (4,)),
        ("water+medicine (cat 1,2)", (1, 2))
    ):
        print(f"  crates {label}:",
              rng((sum(1 for x in crates[i] if x[2] in cats) / len(crates[i])
                   for i in ids), "{:.0%}"))

    print("  crates expiring by hour 300:",
          rng((sum(1 for x in crates[i] if x[5] <= 300) / len(crates[i])
               for i in ids), "{:.0%}"))

    print("  mean alarm priority:",
          rng((sum(a[3] for a in alarms[i]) / len(alarms[i]) for i in ids)))

    print("  alarms per tick (tiers M, L):",
          rng((len(alarms[i]) / (alarms[i][-1][2] + 1) for i in ids
               if len(alarms[i]) > 40), "{:.2f}")
          if any(len(alarms[i]) > 40 for i in ids)
          else "  alarms per tick: tier S only")

    print("  distinct log symbols:",
          rng((len(set("".join(p[2] for p in log[i]))) for i in ids), "{}"),
          "| top symbol share of log:",
          rng((max(("".join(p[2] for p in log[i])).count(ch)
                   for ch in set("".join(p[2] for p in log[i]))) /
               sum(len(p[2]) for p in log[i]) for i in ids), "{:.0%}"))

    print()


print("TRAP CASES\n")

for k in (46, 47, 48, 49):
    cid = f"14-{k}"
    c = [x for x in S["cases"] if x[0] == cid][0]

    V, n = len(locs[cid]), len(crates[cid])
    text = "".join(p[2] for p in sorted(log[cid], key=lambda p: p[1]))

    print(f"{cid}: crates {n}, locations {V}, roads {len(roads[cid])}, "
          f"log symbols {len(text)}, capacity {c[5]}")

    if k == 46:
        cs = sorted(crates[cid], key=lambda r: r[1])

        mono = lambda s: (
            all(a <= b for a, b in zip(s, s[1:]))
            or all(a >= b for a, b in zip(s, s[1:]))
        )

        fields = {
            "value": [r[4] for r in cs],
            "weight": [r[3] for r in cs],
            "expiry": [r[5] for r in cs],
            "serial": [r[6] for r in cs],
            "value per kg": [Fraction(r[4], r[3]) for r in cs]
        }

        print("  monotone in crate_id order:",
              [name for name, s in fields.items() if mono(s)])

    if k == 47:
        w = [r[3] for r in crates[cid]]
        v = [r[4] for r in crates[cid]]
        cap = c[5]

        best = [0] * (cap + 1)

        for a, b in zip(w, v):
            for x in range(cap, a - 1, -1):
                best[x] = max(best[x], best[x - a] + b)

        left, got = cap, 0

        for i in sorted(range(n), key=lambda i: -Fraction(v[i], w[i])):
            if w[i] <= left:
                left -= w[i]
                got += v[i]

        print(f"  greedy by value per kg reaches {got} of the best "
              f"{best[cap]} ({got / best[cap]:.1%})")

    if k == 48:
        adj = [[] for _ in range(V)]

        for r in roads[cid]:
            adj[r[2]].append(r[3])
            adj[r[3]].append(r[2])

        def bfs(s):
            d = [None] * V
            d[s] = 0
            q = deque([s])

            while q:
                x = q.popleft()

                for y in adj[x]:
                    if d[y] is None:
                        d[y] = d[x] + 1
                        q.append(y)

            return d

        d0 = bfs(0)
        far = max(range(V), key=lambda x: d0[x])

        print("  longest distance in roads (double sweep from the HQ):",
              max(bfs(far)))

    if k == 49:
        best = 0

        for L in range(1, 9):
            hit = sum(
                max(text[r::L].count(ch) for ch in set(text[r::L]))
                for r in range(L)
            )

            best = max(best, hit / len(text))

        print(f"  share of the log that repeats one block of at most 8 symbols: {best:.1%}")
