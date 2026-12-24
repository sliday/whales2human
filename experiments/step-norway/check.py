"""Second program, no shared code: like with like. Usage: check.py S299R_Supplement_data.csv"""
import csv
import math
import random
import sys

random.seed(5)
rows = {}
with open(sys.argv[1]) as f:
    for x in csv.DictReader(f):
        rows.setdefault(x["ind"], []).append(x)


def num(x, k):
    try:
        return float(x[k])
    except ValueError:
        return math.nan


share = {}
for tag, v in rows.items():
    v.sort(key=lambda x: num(x, "sfromtot"))
    h = [num(x, "heading_whale") for x in v if not math.isnan(num(x, "heading_whale"))]
    if sum(abs(a - b) < .01 for a, b in zip(h, h[1:])) > len(h) / 2 and "--all" not in sys.argv:  # course over ground, see score.py
        continue
    trains, dive = [], 0
    for a, b in zip(v, v[1:]):
        s, e = num(a, "sfromtot"), num(b, "sfromtot")
        if e - s - num(a, "duration") > 300:
            dive += 1
            continue
        g, n, d, p, q = num(a, "ICI_med"), num(a, "ClickN"), num(a, "depth_first"), num(a, "pitch_first"), num(b, "pitch_first")
        h = abs((num(b, "heading_whale") - num(a, "heading_whale") + 180) % 360 - 180)
        if a["label"] != "RC" or a["ExposureType"] != "BP" or b["ExposureType"] != "BP" or any(map(math.isnan, (g, n, d, p, q, h))):
            continue
        if n >= 8 and .25 < g < 3 and d > 50 and 15 <= e - s <= 120 and max(abs(p), abs(q)) < 1.05:
            trains.append((dive, d, e - s, p, g, h * math.cos((p + q) / 2) / (e - s), b["label"] == "RC"))
    win = tot = 0
    for i, a in enumerate(trains):
        for b in trains[i + 1:]:
            if b[0] != a[0]:
                break
            if abs(a[1] - b[1]) < 60 and abs(math.log(a[2] / b[2])) < .35 and abs(a[3] - b[3]) < .35 and a[6] == b[6] and abs(math.log(a[4] / b[4])) > .1 and a[5] != b[5]:
                tot += 1
                win += (a[4] > b[4]) == (a[5] < b[5])
    if tot >= (10 if "--few" in sys.argv else 50):
        share[tag] = win / tot, tot
x = [a - .5 for a, _ in share.values()]
m = sum(x) / len(x)
z = [sum(e * random.choice((1, -1)) for e in x) / len(x) for _ in range(40000)]
print(f"{len(x)} tags, {sum(b for _, b in share.values())} pairs: the train with the longer gap goes with the slower turn in {100 * (m + .5):.1f}%, over half on {sum(e > 0 for e in x)}, one-sided p over tags {sum(e >= m - 1e-12 for e in z) / 40000:.4f}")
print("   " + ", ".join(f"{t[2:]} {100 * a:.0f} ({b})" for t, (a, b) in share.items()))
