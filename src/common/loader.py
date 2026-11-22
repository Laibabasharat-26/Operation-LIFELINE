"""Data loader for our cases.xlsx and for the master dataset (one CSV per sheet)."""
import csv
import os
from src.common.sorting import ordered

SHEETS = ["cases", "crates", "locations", "roads", "waves", "radio_log", "radio_patterns",
          "radio_reports", "windows", "incidents", "sites", "tour", "pipeline_dims",
          "drum_prices", "sensor_edges", "sensor_cover", "safety_rules", "safety_planted",
          "rations", "claims"]
TEXT_COLS = {"case_id", "type", "text", "pattern", "report_a", "report_b"}


def _convert(row):
    out = {}
    for k, v in row.items():
        if k in TEXT_COLS:
            out[k] = "" if v is None else str(v)
        elif v is None or v == "":
            out[k] = None
        else:
            try:
                out[k] = int(v)
            except (ValueError, TypeError):
                out[k] = v
    return out


def _empty():
    return {s: {} for s in SHEETS}


def _add(data, sheet, row):
    row = _convert(row)
    data[sheet].setdefault(row["case_id"], []).append(row)


def load_workbook_cases(path="data/cases.xlsx"):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    data = _empty()
    for ws in wb.worksheets:
        if ws.title not in data:
            continue
        it = ws.iter_rows(values_only=True)
        header = next(it)
        for r in it:
            if r[0] is None:
                continue
            _add(data, ws.title, dict(zip(header, r)))
    return data


def load_master_csv(folder="data/master"):
    data = _empty()
    for s in SHEETS:
        path = os.path.join(folder, s + ".csv")
        if not os.path.exists(path):
            continue
        with open(path, newline="", encoding="utf-8-sig") as f:       # utf-8-sig: Excel adds a BOM
            for row in csv.DictReader(f):
                _add(data, s, row)
    return data


def load_auto(path=None):
    """Use a folder of CSVs if path is a folder, an .xlsx if it is a file, else try defaults."""
    if path is None:
        if os.path.exists("data/master/cases.csv"):
            path = "data/master"
        else:
            path = "data/cases.xlsx"
    if os.path.isdir(path):
        return load_master_csv(path)
    return load_workbook_cases(path)


def list_cases(data, tier=None):
    """Case ids in master order (the order of the cases sheet)."""
    ids = []
    for cid, rows in data["cases"].items():
        if tier is None or rows[0].get("tier") == tier:
            ids.append(cid)
    return ids


def sample(data, tier, n, seed=14):
    """Cases of a tier at positions s%7, s%7+7, ... first n (project statement 4.3)."""
    ids = list_cases(data, tier)
    return ids[seed % 7::7][:n]


def get_case(data, case_id):
    case = {s: data[s].get(case_id, []) for s in SHEETS if s != "cases"}
    meta = data["cases"].get(case_id)
    case["meta"] = meta[0] if meta else {}
    case["case_id"] = case_id
    return case


def wave_list(case):
    """Sorted distinct wave numbers of the case."""
    return ordered({w["wave_no"] for w in case["waves"]})


def roads_in_waves(case, wave_indices):
    """Set of road_no closed in the given waves. Wave index i means the i-th wave (i mod count)."""
    nums = wave_list(case)
    if not nums:
        return set()
    chosen = {nums[i % len(nums)] for i in wave_indices}
    return {w["road_no"] for w in case["waves"] if w["wave_no"] in chosen}


def all_wave_roads(case):
    return {w["road_no"] for w in case["waves"]}


def radio_text(case):
    """The log text: parts joined in part order."""
    parts = ordered(case["radio_log"], key=lambda r: r["part"])
    return "".join(r["text"] for r in parts)
