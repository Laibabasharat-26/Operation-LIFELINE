"""Seven broken copies of case 14-04 (tier S, study 5 Landslide Corridor).
Each file changes one thing in valid_cases.xlsx. The text after the double underscore in the
file name is the rule label that must reject the file.

  broken_A_disconnected__V4      every road of one location deleted, so the network falls apart
  broken_A_wave_overlap__V4      the same road is closed in two waves
  broken_A_dup_serial__V3        two crates have the same serial
  broken_A_tour_not_perm__V6b    the tour repeats a site
  broken_A_weight_range__V2      a crate weighs 21 kg (the limit is 20)
  broken_A_degree__V7b           one location gets 5 roads (study 5 allows at most 4)
  broken_A_drum_proportional__V2b  every drum price is proportional to length

Run from the project root:  python validator/tests/make_broken_A.py
"""
from mutlib import load, rows, cell, save

CID = "14-04"


def disconnected():
    wb = load()
    roads, waves = wb["roads"], wb["waves"]
    mine = rows(roads, CID)
    ends = [(cell(roads, r, "u").value, cell(roads, r, "v").value, cell(roads, r, "road_no").value) for r in mine]
    victim = max(max(u, v) for u, v, _ in ends)                 # the highest-numbered location
    gone = {no for u, v, no in ends if victim in (u, v)}
    for r in sorted(mine, reverse=True):                         # delete from the bottom up
        if cell(roads, r, "road_no").value in gone:
            roads.delete_rows(r)
    for r in sorted(rows(waves, CID), reverse=True):             # waves must not point at deleted roads
        if cell(waves, r, "road_no").value in gone:
            waves.delete_rows(r)
    save(wb, "broken_A_disconnected__V4")


def wave_overlap():
    wb = load()
    waves = wb["waves"]
    mine = rows(waves, CID)
    first = [r for r in mine if cell(waves, r, "wave_no").value == 1][0]
    second = [r for r in mine if cell(waves, r, "wave_no").value == 2][0]
    cell(waves, second, "road_no").value = cell(waves, first, "road_no").value
    save(wb, "broken_A_wave_overlap__V4")


def dup_serial():
    wb = load()
    crates = wb["crates"]
    mine = rows(crates, CID)
    cell(crates, mine[1], "serial").value = cell(crates, mine[0], "serial").value
    save(wb, "broken_A_dup_serial__V3")


def tour_not_perm():
    wb = load()
    tour = wb["tour"]
    mine = rows(tour, CID)
    cell(tour, mine[2], "site_no").value = cell(tour, mine[1], "site_no").value
    save(wb, "broken_A_tour_not_perm__V6b")


def weight_range():
    wb = load()
    crates = wb["crates"]
    cell(crates, rows(crates, CID)[0], "weight").value = 21
    save(wb, "broken_A_weight_range__V2")


def degree():
    wb = load()
    roads, locs = wb["roads"], wb["locations"]
    mine = rows(roads, CID)
    V = len(rows(locs, CID))
    pairs = {(cell(roads, r, "u").value, cell(roads, r, "v").value) for r in mine}
    count = {}
    for u, v in pairs:
        count[u] = count.get(u, 0) + 1
        count[v] = count.get(v, 0) + 1
    hub = max(count, key=count.get)
    new = []
    for x in range(V):
        if len(new) + count[hub] >= 5:                           # 5 roads is more than the 4 allowed
            break
        pair = (min(hub, x), max(hub, x))
        if x != hub and pair not in pairs:
            new.append(pair)
    last = mine[-1]
    roads.insert_rows(last + 1, amount=len(new))
    next_no = max(cell(roads, r, "road_no").value for r in mine) + 1
    for i, (u, v) in enumerate(new):
        row = last + 1 + i
        for name, value in (("case_id", CID), ("road_no", next_no + i), ("u", u), ("v", v),
                            ("minutes", 10), ("cable", 10)):
            cell(roads, row, name).value = value
    save(wb, "broken_A_degree__V7b")


def drum_proportional():
    wb = load()
    drum = wb["drum_prices"]
    for r in rows(drum, CID):
        cell(drum, r, "price").value = 5 * cell(drum, r, "length").value
    save(wb, "broken_A_drum_proportional__V2b")


if __name__ == "__main__":
    disconnected()
    wave_overlap()
    dup_serial()
    tour_not_perm()
    weight_range()
    degree()
    drum_proportional()