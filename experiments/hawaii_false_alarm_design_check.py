#!/usr/bin/env python3
"""Independent standard-library recount of the fixed Hawaii audit tables."""
import csv
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent
with open(root / "hawaii-codas-false-alarms-minutes.csv", encoding="utf-8-sig", newline="") as f:
    minutes = list(csv.DictReader(f))
with open(root / "hawaii-codas-false-alarms-judged.csv", encoding="utf-8-sig", newline="") as f:
    marks = list(csv.DictReader(f))
primary = [r for r in marks if r["group"] == "false alarm check: rule"]
by_place_n = defaultdict(int)
by_place_rows = defaultdict(list)
for r in minutes:
    by_place_n[r["place"]] += int(r["rule"])
for r in primary:
    by_place_rows[r["place"]].append(r)
accepted = sum(r["judge_1"] in ("C", "B") and r["judge_2"] in ("C", "B") for r in primary)
assert len(minutes) == 10570 and sum(by_place_n.values()) == 616
assert len(by_place_n) == 27 and sum(n > 0 for n in by_place_n.values()) == 16
assert len(primary) == 80 and max(map(len, by_place_rows.values())) == 10 and accepted == 3
assert abs(accepted/616 - 3/616) < 1e-12
assert abs((accepted + 616-len(primary))/616 - 539/616) < 1e-12
print("Independent check passed: 10,570 minutes; 616 candidates; 27 IDs / 16 candidate-bearing; sample 3/80; cap 10; bounds 3/616–539/616")
