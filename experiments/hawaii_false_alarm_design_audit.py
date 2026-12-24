#!/usr/bin/env python3
"""Finite-frame and place-cap audit of the #1764 Hawaii false-alarm sample."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "hawaii-codas-false-alarms-minutes.csv": "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28",
    "hawaii-codas-false-alarms-judged.csv": "21c08f06f6c55392706c57a743c3a271499aed8a6b0fe206dc7bae3eec954371",
}
RULE = "false alarm check: rule"
GOOD = {"C", "B"}
for name, digest in FILES.items():
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
with (HERE / "hawaii-codas-false-alarms-minutes.csv").open(encoding="utf-8-sig", newline="") as f:
    minutes = list(csv.DictReader(f))
with (HERE / "hawaii-codas-false-alarms-judged.csv").open(encoding="utf-8-sig", newline="") as f:
    judged = list(csv.DictReader(f))

frame = Counter()
for m in minutes:
    frame[m["place"]] += int(m["rule"])
sample = [r for r in judged if r["group"] == RULE]
by_place = defaultdict(list)
for r in sample:
    by_place[r["place"]].append(r)
assert len(minutes) == 10570 and sum(frame.values()) == 616
assert len(frame) == 27 and sum(v > 0 for v in frame.values()) == 16
assert len(sample) == 80 and max(map(len, by_place.values())) <= 10
both = lambda r: r["judge_1"] in GOOD and r["judge_2"] in GOOD
one = lambda r: r["judge_1"] in GOOD or r["judge_2"] in GOOD
accepted = sum(both(r) for r in sample)
assert accepted == 3
p = accepted / len(sample)
z = 1.959963984540054
den = 1 + z*z/len(sample)
center = (p + z*z/(2*len(sample))) / den
half = z * math.sqrt(p*(1-p)/len(sample) + z*z/(4*len(sample)**2)) / den
lo, hi = center-half, center+half
leave = [(accepted-sum(both(r) for r in rows))/(len(sample)-len(rows)) for rows in by_place.values() if len(rows) < len(sample)]
print(f"frame: {len(minutes)} minutes; {sum(frame.values())} candidates; {len(frame)} place IDs ({sum(v > 0 for v in frame.values())} with candidates)")
print(f"judged rule stratum: {len(sample)} rows; {len(by_place)} sampled places; max/place {max(map(len, by_place.values()))}; both accept {accepted}; either accepts {sum(one(r) for r in sample)}")
print(f"sample fraction {p:.4f}; Wilson 95% [{lo:.4f}, {hi:.4f}]")
print("place | frame_N | judged_n | both_accept")
for place in sorted(frame, key=int):
    rows = by_place[place]
    print(f"{place} | {frame[place]} | {len(rows)} | {sum(both(r) for r in rows)}")
print(f"leave-one-sampled-place-out sample fraction range [{min(leave):.4f}, {max(leave):.4f}]")
print(f"operational-label finite-frame bounds absent inclusion probabilities: [{accepted}/616, {accepted + 616-len(sample)}/616] = [{accepted/616:.4f}, {(accepted+616-len(sample))/616:.4f}]")
