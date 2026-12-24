#!/usr/bin/env python3
"""Exploratory Gulf coda screen-yield diagnostic, frozen in the linked plan."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    "gulf-codas-hours.csv": "d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb",
    "gulf-codas-minutes.csv": "612fe3855668568b975c173121de5dbf33269713aaf9cedfc81974548482db72",
    "gulf-codas.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "gulf-codas-second.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
}


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def key(hour, start, clicks):
    return hour, round(float(start), 4), int(clicks)


def main():
    for name, expected in FILES.items():
        digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if digest != expected:
            raise SystemExit(f"input hash mismatch: {name}: {digest}")

    hours = read_csv("gulf-codas-hours.csv")
    minutes = {row["hour"]: row for row in read_csv("gulf-codas-minutes.csv")}
    encounters = {}
    screen = {}
    for row in hours:
        hour, encounter = row["hour"], row["encounter"]
        if hour not in minutes or hour in encounters:
            raise SystemExit(f"missing or duplicate selected hour: {hour}")
        encounters[hour] = encounter
        screen[hour] = int(minutes[hour]["coda"]) + int(minutes[hour]["run"])

    labels = {}
    for row in read_csv("gulf-codas-second.csv"):
        if row["what"] not in {"loud", "both", "run"}:
            continue
        k = key(row["hour"], row["start"], row["clicks"])
        yes = int(row["yes"])
        if k in labels and labels[k] != yes:
            raise SystemExit(f"conflicting second-look labels: {k}")
        labels[k] = yes

    calls = read_csv("gulf-codas.csv")
    seen = set()
    accepted = defaultdict(int)
    accepted_before = 0
    accepted_total = 0
    for row in calls:
        hour = row["hour"]
        start = float(row["start"])
        if hour not in encounters or row["kind"] != "coda" or not (0 <= start < 3600):
            continue
        k = key(hour, start, row["clicks"])
        if k in seen:
            raise SystemExit(f"duplicate coda table key: {k}")
        seen.add(k)
        if labels.get(k) == 2:
            accepted_total += 1
            if start < 50:
                accepted_before += 1
            else:
                accepted[hour] += 1

    grouped = defaultdict(lambda: {"hours": [], "screen_sum": 0, "accepted": 0})
    for hour, encounter in encounters.items():
        g = grouped[encounter]
        g["hours"].append(hour)
        g["screen_sum"] += screen[hour]
        g["accepted"] += accepted[hour]

    data = []
    for encounter, g in grouped.items():
        exposure_hours = len(g["hours"])
        data.append({
            "encounter": encounter,
            "hours": exposure_hours,
            "screen": g["screen_sum"] / exposure_hours,
            "rate": g["accepted"] / exposure_hours,
            "accepted": g["accepted"],
        })
    data.sort(key=lambda row: (int(row["encounter"]), row["encounter"]))
    if len(hours) != 40 or len(data) != 36:
        raise SystemExit(f"coverage mismatch: {len(hours)} hours, {len(data)} encounters")

    predicted_screen, predicted_mean = {}, {}
    for held in data:
        train = [row for row in data if row["encounter"] != held["encounter"]]
        mean_x = math.fsum(row["screen"] for row in train) / len(train)
        mean_y = math.fsum(row["rate"] for row in train) / len(train)
        var_x = math.fsum((row["screen"] - mean_x) ** 2 for row in train)
        cov_xy = math.fsum((row["screen"] - mean_x) * (row["rate"] - mean_y) for row in train)
        slope = cov_xy / var_x if var_x else 0.0
        pred = mean_y + slope * (held["screen"] - mean_x)
        predicted_screen[held["encounter"]] = max(0.0, pred)
        predicted_mean[held["encounter"]] = max(0.0, mean_y)

    mse_screen = math.fsum((r["rate"] - predicted_screen[r["encounter"]]) ** 2 for r in data) / len(data)
    mse_mean = math.fsum((r["rate"] - predicted_mean[r["encounter"]]) ** 2 for r in data) / len(data)
    diff = mse_screen - mse_mean
    criterion = "SCREEN YIELD PREDICTS BETTER" if diff < 0 else "NO PREDICTIVE CONTROL"

    lines = [
        "Gulf screen-yield diagnostic · exploratory selected-hour reanalysis",
        "40 selected one-hour files; 36 encounter units (4 have two files)",
        "Outcome: two-judge accepted table codas at 50 <= start < 3600 s, per 3,550 s hour",
        f"Two-judge accepted table codas in full hours: {accepted_total}; excluded in first 50 s: {accepted_before}; scored later: {sum(r['accepted'] for r in data)}",
        "LOO models: OLS held-encounter rate on mean first-50s coda+run count; vs training mean rate; negative predictions clamped to 0",
        f"MSE screen-yield model: {mse_screen:.9f}",
        f"MSE mean-rate baseline:  {mse_mean:.9f}",
        f"MSE difference (screen - mean): {diff:+.9f}",
        f"Frozen criterion: {criterion} (strictly lower screen-model MSE required)",
        "",
        "encounter,files,screen_coda_run_per_hour,accepted_later_codas,observed_rate,loo_screen_prediction,loo_mean_prediction",
    ]
    for r in data:
        e = r["encounter"]
        lines.append(
            f"{e},{r['hours']},{r['screen']:.6f},{r['accepted']},{r['rate']:.6f},"
            f"{predicted_screen[e]:.6f},{predicted_mean[e]:.6f}"
        )
    report = "\n".join(lines) + "\n"
    (ROOT / "gulf-coda-screen-control-result.txt").write_text(report, encoding="utf-8", newline="\n")
    print(report, end="")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
