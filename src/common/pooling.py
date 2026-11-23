"""Pooling of consecutive master cases (project statement 4.3). Networks are never pooled."""
from src.common.sorting import ordered


def pool_cases(cases):
    """cases: list of case dicts (from get_case). Returns one pooled case dict.
    crates appended; windows of case i shifted by 1440*i; alarm ticks shifted past the last
    tick of the previous case; site coordinates shifted by (1000*(i%100), 1000*(i//100));
    logs joined by one underscore. Ids are renumbered from 1 (sites from 0)."""
    pooled = {"crates": [], "windows": [], "incidents": [], "sites": [], "pipeline_dims": [],
              "meta": dict(cases[0]["meta"]) if cases else {}}
    texts, reports_a, reports_b = [], [], []
    next_crate = next_window = next_alarm = 1
    tick_offset = 0
    for i, c in enumerate(cases):
        for r in c["crates"]:
            row = dict(r)
            row["crate_id"] = next_crate
            next_crate += 1
            pooled["crates"].append(row)
        for r in c["windows"]:
            row = dict(r)
            row["window_id"] = next_window
            row["start"] += 1440 * i
            row["finish"] += 1440 * i
            next_window += 1
            pooled["windows"].append(row)
        last_tick = tick_offset
        for r in c["incidents"]:
            row = dict(r)
            row["alarm_id"] = next_alarm
            row["tick"] += tick_offset
            next_alarm += 1
            last_tick = max(last_tick, row["tick"])
            pooled["incidents"].append(row)
        tick_offset = last_tick + 1
        for r in c["sites"]:
            row = dict(r)
            row["x"] += 1000 * (i % 100)
            row["y"] += 1000 * (i // 100)
            pooled["sites"].append(row)
        texts.append(_radio(c))
        for r in c["radio_reports"]:
            reports_a.append(r["report_a"])
            reports_b.append(r["report_b"])
    for k, s in enumerate(pooled["sites"]):
        s["site_no"] = k
    pooled["radio_text"] = "_".join(texts)
    pooled["report_a"] = "_".join(reports_a)
    pooled["report_b"] = "_".join(reports_b)
    return pooled


def _radio(c):
    parts = ordered(c["radio_log"], key=lambda r: r["part"])
    return "".join(r["text"] for r in parts)
