"""Post hoc check of the neighbour averages. See challenge.md."""

from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from runpy import run_path
from statistics import fmean

analysis = run_path(str(Path(__file__).with_name("score.py")))
data = analysis["load"]()
cases = analysis["score"](data, 120)
groups, savings = analysis["groups"], analysis["savings"]

# A single matching pair of printed numbers is only a consistency check.
by_time = defaultdict(list)
for row in data:
    by_time[row["recording"], row["second"]].append(row)

unique = {}
for batch in by_time.values():
    for b in batch:
        cue = b["neighbours_depth_m"], b["neighbours_rate"]
        others = [
            a for a in batch if a is not b and (a["depth_m"], a["last_rate"]) == cue
        ]
        if len(others) == 1:
            unique[b["line"]] = others[0]["line"]

mutual = {i: data[j - 2]["whale"] for i, j in unique.items() if unique.get(j) == i}
both = [r for r in cases if r["line"] in unique and r["old"] in unique]
pairs = [r for r in both if r["line"] in mutual and r["old"] in mutual]
same = [r for r in pairs if mutual[r["line"]] == mutual[r["old"]]]
print(
    "Both unique, both reciprocal, same partner number",
    len(both),
    len(pairs),
    len(same),
)
days = groups(same, "day")
print("same partner by date", {day: len(part) for day, part in days.items()})
if days:
    for k in ("M", "projected", "H"):
        print(k, "minus F", fmean(savings(part, k) for part in days.values()))

dates = groups(cases, "day")
for case in dates.pop("20200503"):
    print(
        "May 3 old/new lines",
        case["old"],
        case["line"],
        "y",
        float(case["y"]),
        {k: float(v) for k, v in case["p"].items()},
    )
for k, model in [("M", "projected"), ("M", "F"), ("projected", "F")]:
    print(
        "without May 3",
        k,
        "minus",
        model,
        fmean(savings(d, k, model) for d in dates.values()),
    )

# Post hoc calendar audit. Three files start just before midnight UTC.
relabelled = []
moved = defaultdict(int)
for case in cases:
    stamp = datetime.strptime(case["file"].split(".")[1], "%Y%m%dT%H%M%SZ")
    t = int(data[case["line"] - 2]["second"])
    day = (stamp + timedelta(seconds=t)).strftime("%Y%m%d")
    if day != case["day"]:
        moved[case["file"]] += 1
    relabelled.append({**case, "day": day})
print("moved to next day", dict(moved))
by_decision = groups(relabelled, "day")
for k in ("M", "H"):
    daily = [savings(part, k) for part in by_decision.values()]
    print(
        "decision dates",
        len(daily),
        k,
        "minus F",
        fmean(daily),
        analysis["interval"](daily),
    )
