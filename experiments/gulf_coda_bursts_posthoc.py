#!/usr/bin/env python3
"""Explicitly post-hoc concentration, timing-window and close-pair checks."""
import bisect
import csv
import hashlib
import itertools
import random
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
HASHES = {
    "gulf-codas.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "gulf-codas-second.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
    "gulf-codas-hours.csv": "d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb",
    "gulf-codas-sources.csv": "8927428ede446bd5edaf12bc8334c8515a46188846fb76d8b9a963a80ef2c3e0",
}


def read(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def pair_count(times, lo, hi):
    return sum(lo < abs(a - b) < hi for a, b in itertools.combinations(times, 2))


def expectation(counts, lo, hi, length):
    chance = 2 * (hi - lo) / length - (hi * hi - lo * lo) / length**2
    return sum(n * (n - 1) / 2 * chance for n in counts)


for name, digest in HASHES.items():
    assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest
votes = {(r["hour"], round(float(r["start"]), 3), int(r["clicks"]))
         for r in read("gulf-codas-second.csv")
         if r["what"] in ("loud", "both", "run") and int(r["yes"]) == 2}
manifest = {r["hour"]: int(r["encounter"]) for r in read("gulf-codas-hours.csv")}
starts = defaultdict(list)
all_matched = set()
for r in read("gulf-codas.csv"):
    key = (r["hour"], round(float(r["start"]), 3), int(r["clicks"]))
    t = float(r["start"])
    if r["kind"] == "coda" and key in votes and r["hour"] in manifest:
        all_matched.add(key)
        if 50 <= t < 3600:
            starts[r["hour"]].append(t)

assert len(all_matched) == 82
by_hour = {h: sorted(t) for h, t in starts.items()}
assert sum(map(len, by_hour.values())) == 78
print("POST-HOC only; these checks do not replace the frozen primary statistic.")
leaders = sorted(((pair_count(t, 8, 60), h, t) for h, t in by_hour.items()), reverse=True)
for pairs, hour, times in leaders[:2]:
    print(f"dominant hour {hour}: {len(times)} events, {pairs} pairs; start range {min(times):.4f}-{max(times):.4f}s")
assert [(h, len(ts), pairs) for pairs, h, ts in leaders[:2]] == [
    ("2018-07-09T10:55:00", 34, 103), ("2018-06-28T10:49:44", 15, 66)
]
assert sum(row[0] for row in leaders[:2]) == 169
print(f"top two: {sum(x[0] for x in leaders[:2])}/174 pairs; {sum(len(x[2]) for x in leaders[:2])}/78 events")

# Re-evaluate after discarding the first 200 s in every selected file.
cut = {h: [t for t in ts if t >= 200] for h, ts in by_hour.items()}
cut = {h: ts for h, ts in cut.items() if ts}
cut_total = sum(map(len, cut.values()))
cut_pairs = sum(pair_count(ts, 8, 60) for ts in cut.values())
cut_exp = expectation([len(ts) for ts in cut.values()], 8, 60, 3400)
assert cut_total == 59 and cut_pairs == 108
rng = random.Random(4901766)
null = []
for _ in range(100_000):
    total = 0
    for h in sorted(cut):
        n = len(cut[h])
        if n > 1:
            draw = sorted(200 + rng.random() * 3400 for _ in range(n))
            total += sum(bisect.bisect_left(draw, t + 60, i + 1) - bisect.bisect_right(draw, t + 8, i + 1)
                         for i, t in enumerate(draw))
    null.append(total)
null.sort()
p = (1 + sum(x >= cut_pairs for x in null)) / 100001
print(f"post-hoc start>=200s: {cut_total} events, {cut_pairs} pairs, analytic null={cut_exp:.6f}, MC mean={sum(null)/len(null):.6f}, 95%=[{null[2500]},{null[97500]}], p={p:.6f}")
print("200 s-cut simulation seed=4901766; draw order is sorted hour ID, then event")

# Merge event starts less than 1 s apart, retaining the earliest in each chain.
merged = {}
for h, times in by_hour.items():
    retained = []
    for t in times:
        if not retained or t - retained[-1] >= 1:
            retained.append(t)
    merged[h] = retained
merged_count = sum(map(len, merged.values()))
merged_pairs = sum(pair_count(ts, 8, 60) for ts in merged.values())
merged_exp = expectation([len(ts) for ts in merged.values()], 8, 60, 3550)
assert merged_count == 72 and merged_pairs == 132
print(f"post-hoc greedy merge gaps<1s: {merged_count} events, {merged_pairs} pairs, analytic uniform null={merged_exp:.6f}, ratio={merged_pairs/merged_exp:.6f}")

print("post-hoc disjoint lag bands (observed / conditional-uniform expectation):")
for lo, hi in ((8, 60), (60, 120), (120, 200), (200, 300), (300, 600)):
    obs = sum(pair_count(ts, lo, hi) for ts in by_hour.values())
    exp = expectation([len(ts) for ts in by_hour.values()], lo, hi, 3550)
    print(f"  {lo}-{hi}s: {obs} / {exp:.6f} = {obs/exp:.3f}")
wide = sum(pair_count(ts, 8, 600) for ts in by_hour.values())
wide_exp = expectation([len(ts) for ts in by_hour.values()], 8, 600, 3550)
print(f"post-hoc cumulative 8-600s: {wide} / {wide_exp:.6f} = {wide/wide_exp:.3f}")
