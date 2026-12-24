"""Independent stdlib recount plus post-score leave-one-encounter-out diagnostics."""
from pathlib import Path
import csv

rows = list(csv.DictReader(Path(__file__).with_name("hawaii-codas-planted.csv").open(newline="", encoding="utf-8")))
levels = (12, 15, 18, 21)
encounters = sorted({r["encounter"] for r in rows})
cell = {(r["encounter"], int(r["level_db_from"]), r["how"], r["directions"]): r for r in rows}
assert len(cell) == len(rows)
metrics = {
    "any_run": lambda r: int(r["whole"]) + int(r["changed"]) + int(r["other_run"]),
    "coda_run": lambda r: int(r["whole"]) + int(r["changed"]),
    "whole": lambda r: int(r["whole"]),
}
by_metric = {name: {} for name in metrics}
for enc in encounters:
    per_metric = {name: [] for name in metrics}
    used_levels = []
    for level in levels:
        keys = [(enc, level, mode, crowd) for mode in ("made", "real") for crowd in ("0-2", "6+")]
        if not all(key in cell and int(cell[key]["hidden"]) for key in keys):
            continue
        used_levels.append(level)
        for name, numerator in metrics.items():
            def rate(mode, crowd):
                r = cell[(enc, level, mode, crowd)]
                return numerator(r) / int(r["hidden"])
            per_metric[name].append(rate("real", "6+") - rate("real", "0-2") - rate("made", "6+") + rate("made", "0-2"))
    assert used_levels == list(levels), (enc, used_levels)
    print(enc, "levels", used_levels)
    for name, values in per_metric.items():
        by_metric[name][enc] = sum(values) / len(values)
        print(f"  {name}={by_metric[name][enc]:+.6f}")

for name, values in by_metric.items():
    mean = sum(values.values()) / len(values)
    print(f"{name} mean={mean:+.6f}")
    loo = {omit: sum(v for date, v in values.items() if date != omit) / (len(values) - 1) for omit in values}
    print("  leave-one-encounter-out", " ".join(f"omit {date} {value:+.6f}" for date, value in loo.items()))
    se = ((len(loo) - 1) / len(loo) * sum((x - mean) ** 2 for x in loo.values())) ** 0.5
    print(f"  {name} encounter jackknife SE={se:.6f}")

# Post-score diagnostics: pooled ceiling and the July 19 crowded cell denominators.
primary = [r for r in rows if int(r["level_db_from"]) in levels]
for mode, crowd in (("made", "0-2"), ("made", "6+"), ("real", "0-2"), ("real", "6+")):
    selected = [r for r in primary if r["how"] == mode and r["directions"] == crowd]
    n = sum(int(r["hidden"]) for r in selected)
    hit = sum(metrics["any_run"](r) for r in selected)
    print(f"pooled {mode}/{crowd} any-run={hit}/{n} ({hit/n:.6f})")
print("July 19 crowded hidden, levels 12/15/18/21")
for mode in ("real", "made"):
    print(mode, [int(cell[("2017-07-19", level, mode, "6+")]["hidden"]) for level in levels])
