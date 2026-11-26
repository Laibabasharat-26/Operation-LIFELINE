"""Command line interface. Examples (run from the repo root):
    python -m src.campaign.cli --list
    python -m src.campaign.cli --case 14-04
    python -m src.campaign.cli --case 14-47 --baseline
    python -m src.campaign.cli --case 14-04 --days 7 --brief
    python -m src.campaign.cli --data data/master --case <id>"""
import argparse
import sys

from src.common import loader
from src.campaign import coordinator


def fmt(v):
    return "-" if v is None else str(v)


def short(items, n=8):
    items = list(items)
    return ", ".join(str(x) for x in items[:n]) + (" ... (%d in all)" % len(items) if len(items) > n else "")


def print_run(title, records, detail=True):
    print("\n=== %s ===" % title)
    head = "%-4s %-18s %-7s %-7s %-12s %-8s %-8s %-9s %-9s %-8s %-8s" % (
        "Day", "Event", "Closed", "Target", "Route", "Cost", "Load", "Win.cnt", "Win.val", "Backlog", "Wait")
    print(head)
    print("-" * len(head))
    for r in records:
        print("%-4d %-18s %-7d %-7d %-12s %-8s %-8s %-9s %-9s %-8s %-8s" % (
            r["day"], r["event"], r["blocked_roads"], r["target"], r["route_status"],
            fmt(r["route_cost"]), fmt(r["load_value"]), r["windows_count"], r["windows_value"],
            r["max_backlog"], r["mean_wait"]))
        if detail:
            if r["route"]:
                print("      route (%d stops): %s" % (r["route_stops"], short(r["route"])))
            if r["loaded"]:
                print("      loaded crates (%d, weight %s): %s" % (len(r["loaded"]), fmt(r["load_weight"]), short(r["loaded"])))
            print("      windows: %d unavailable today; best count %d (worth %d), best value %d (%d windows)" % (
                r["windows_unavailable"], r["windows_count"], r["windows_count_value"],
                r["windows_value"], r["windows_value_count"]))
            print("      alarms: %d, first released %s" % (r["alarms"], short(r["first_released"])))
            print("      checks: " + "; ".join(r["checks"]))
        if r.get("note"):
            print("      note: %s" % r["note"])
        if r["errors"]:
            print("      CONSTRAINT VIOLATIONS: %s" % "; ".join(r["errors"]))
    print("Columns: Closed = closed roads, Cost = route cost (min+penalty), Load = value loaded,")
    print("Win.cnt = most windows staffed, Win.val = most window value staffed (two different schedules),")
    print("Backlog = largest alarm queue, Wait = mean ticks an alarm waited.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="LIFELINE seven-day campaign")
    ap.add_argument("--data", default=None, help="folder of master CSVs or a cases.xlsx file")
    ap.add_argument("--case", help="case id, e.g. 14-04")
    ap.add_argument("--list", action="store_true", help="list case ids")
    ap.add_argument("--baseline", action="store_true", help="also run the baselines and compare")
    ap.add_argument("--days", type=int, default=7, help="how many campaign days to play, 1 to 7 (default 7)")
    ap.add_argument("--brief", action="store_true", help="one line per day, without the decision details")
    a = ap.parse_args(argv)
    data = loader.load_auto(a.data)
    if a.list:
        for cid in loader.list_cases(data):
            print(cid, data["cases"][cid][0]["tier"])
        return 0
    if not a.case:
        print("give --case <id> or --list")
        return 1
    if a.case not in data["cases"]:
        print("unknown case id %s (use --list)" % a.case)
        return 1
    case = loader.get_case(data, a.case)
    meta = case["meta"]
    print("Case %s, tier %s, scenario %s, capacity %s" % (a.case, meta["tier"], meta["scenario"], meta["capacity"]))
    if not 1 <= a.days <= 7:
        print("--days must be between 1 and 7")
        return 1
    primary = coordinator.run_campaign(case, days=a.days)
    if primary and primary[0].get("warnings"):
        print("Input warnings (rows skipped by the modules): " + "; ".join(primary[0]["warnings"][:5]))
    print_run("PRIMARY (Dijkstra, knapsack DP, interval DP, heap)", primary, not a.brief)
    if a.baseline:
        base = coordinator.run_campaign(case, use_baseline=True, days=a.days)
        print_run("BASELINE (Bellman-Ford, greedy load, greedy-by-value windows, linear scan)", base, not a.brief)
        print("\n=== DIFFERENCE (primary vs baseline) ===")
        for row in coordinator.compare(primary, base):
            print("Day %d: " % row["day"] + ", ".join("%s %s/%s" % (k, fmt(v[0]), fmt(v[1]))
                                                       for k, v in row.items() if k != "day"))
    bad = sum(len(r["errors"]) for r in primary)
    print("\nInvariant errors in the primary run: %d" % bad)
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
