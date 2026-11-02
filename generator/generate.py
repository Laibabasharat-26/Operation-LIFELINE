import random
from openpyxl import Workbook

SEED = 14  # group number


# ---------- the 20 sheets, in the required order, with exact headers ----------
SHEETS = {
    "cases": ["case_id", "group_seed", "case_no", "tier", "scenario", "capacity",
              "target_0", "target_1", "target_2", "edit_bound", "tour_length",
              "sensor_nodes", "sensor_k", "safety_vars", "rations_target"],
    "crates": ["case_id", "crate_id", "cat", "weight", "value", "expiry", "serial"],
    "locations": ["case_id", "loc_id", "type", "penalty"],
    "roads": ["case_id", "road_no", "u", "v", "minutes", "cable"],
    "waves": ["case_id", "wave_no", "road_no"],
    "radio_log": ["case_id", "part", "text"],
    "radio_patterns": ["case_id", "pattern_no", "pattern", "count"],
    "radio_reports": ["case_id", "report_a", "report_b"],
    "windows": ["case_id", "window_id", "start", "finish", "value"],
    "incidents": ["case_id", "alarm_id", "tick", "priority"],
    "sites": ["case_id", "site_no", "x", "y"],
    "tour": ["case_id", "step", "site_no"],
    "pipeline_dims": ["case_id", "idx", "dim"],
    "drum_prices": ["case_id", "length", "price"],
    "sensor_edges": ["case_id", "u", "v"],
    "sensor_cover": ["case_id", "node"],
    "safety_rules": ["case_id", "rule_no", "lit_1", "lit_2", "lit_3"],
    "safety_planted": ["case_id", "switch", "value"],
    "rations": ["case_id", "item", "value", "planted"],
    "claims": ["case_id", "cargo_opt", "window_count_opt", "window_value_opt",
               "drum_opt", "tour_opt", "cover_min"],
}


# ---------- case plan ----------
def tier_of(k):
    if k <= 19:
        return "S"
    if k <= 39:
        return "M"
    if k <= 45:
        return "L"
    return "X"


def scenario_of(k):
    return (k % 6) + 1


def case_id_of(k):
    return f"{SEED}-{k:02d}"


def rng_for(k):
    # all randomness for case k comes from the seed and the case number
    return random.Random(f"{SEED}-{k}")


# ---------- main ----------
def main():
    rows = {name: [] for name in SHEETS}

    for k in range(50):
        cid = case_id_of(k)
        rng = rng_for(k)
        tier = tier_of(k)
        scenario = scenario_of(k)
        print(cid, "tier", tier, "scenario", scenario)
        # later: call one function per module here, e.g.
        # make_crates(cid, rng, tier, rows)

    wb = Workbook()
    wb.remove(wb.active)  # remove the default empty sheet
    for name, headers in SHEETS.items():
        ws = wb.create_sheet(name)
        ws.append(headers)
        for r in rows[name]:
            ws.append(r)
    wb.save("cases.xlsx")
    print("Saved cases.xlsx")


if __name__ == "__main__":
    main()