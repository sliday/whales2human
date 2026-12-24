#!/usr/bin/env python3
"""Independent direct-pair recount of the frozen Gulf burst statistic."""
import csv
import hashlib
import itertools
from pathlib import Path

BASE = Path(__file__).resolve().parent
EXPECTED = {
    "gulf-codas.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "gulf-codas-second.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
    "gulf-codas-hours.csv": "d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb",
    "gulf-codas-sources.csv": "8927428ede446bd5edaf12bc8334c8515a46188846fb76d8b9a963a80ef2c3e0",
}


def load(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


for name, digest in EXPECTED.items():
    assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest, name
manifest = {row["hour"]: row["encounter"] for row in load("gulf-codas-hours.csv")}
accepted = set()
for row in load("gulf-codas-second.csv"):
    if row["what"] in ("loud", "both", "run") and row["yes"] == "2":
        accepted.add((row["hour"], f"{float(row['start']):.3f}", row["clicks"]))
starts = {hour: [] for hour in manifest}
all_matched = set()
for row in load("gulf-codas.csv"):
    key = (row["hour"], f"{float(row['start']):.3f}", row["clicks"])
    if row["kind"] == "coda" and key in accepted and row["hour"] in manifest:
        all_matched.add(key)
        if float(row["start"]) >= 50.0:
            starts[row["hour"]].append(float(row["start"]))
assert len(manifest) == 40 and len(set(manifest.values())) == 36
assert len(all_matched) == 82


def direct_pairs(values):
    return sum(8.0 < abs(a - b) < 60.0 for a, b in itertools.combinations(values, 2))


def expected_count(n):
    length = 3550.0
    probability = 2.0 * (60.0 - 8.0) / length - (60.0**2 - 8.0**2) / length**2
    return n * (n - 1) / 2.0 * probability

by_encounter = {enc: [] for enc in set(manifest.values())}
for hour, times in starts.items():
    by_encounter[manifest[hour]].extend(times)
t_obs = sum(direct_pairs(times) for times in starts.values())
expected_total = sum(expected_count(len(times)) for times in starts.values())
assert sum(map(len, starts.values())) == 78
assert t_obs == 174
assert abs(expected_total - 20.774880) < 0.000001
print(f"independent keys=82 after_first_50=78 pairs={t_obs} expected={expected_total:.6f} ratio={t_obs/expected_total:.6f}")
for encounter, values in sorted(by_encounter.items(), key=lambda x: int(x[0])):
    removed_hours = {h for h, e in manifest.items() if e == encounter}
    obs = t_obs - sum(direct_pairs(starts[h]) for h in removed_hours)
    exp = sum(expected_count(len(ts)) for h, ts in starts.items() if h not in removed_hours)
    print(f"encounter {encounter}: {obs}/{exp:.6f}={obs/exp:.6f}")
assert all((t_obs - sum(direct_pairs(starts[h]) for h, e in manifest.items() if e == enc)) >
           sum(expected_count(len(ts)) for h, ts in starts.items() if manifest[h] != enc)
           for enc in set(manifest.values()))
