"""Second program for plan-2.md, no shared code: pairs of like trains with unlike speed. Usage: speed_check.py S299R_Supplement_data.csv"""
import csv
import math
import sys

rows = {}
with open(sys.argv[1]) as f:
    for x in csv.DictReader(f):
        rows.setdefault(x["ind"], []).append(x)
F = ("sfromtot", "duration", "ICI_med", "ClickN", "depth_first", "depth_last", "pitch_mean", "heading_whale")
sxy = sxx = win = tot = 0
tags = {}
for tag, v in rows.items():
    h = [float(x["heading_whale"]) for x in v if x["heading_whale"] not in ("", "NA")]
    if sum(abs(a - b) < .01 for a, b in zip(h, h[1:])) > len(h) / 2 and "--all" not in sys.argv:  # course over ground, see score.py
        continue
    z = []
    for x in v:
        try:
            z.append(([float(x[k]) for k in F], x["label"], x["ExposureType"]))
        except ValueError:
            z.append((None, x["label"], x["ExposureType"]))
    train, dive, last = [], 0, None
    for (a, la, ea), (b, lb, eb) in zip(z, z[1:]):
        if a is None or b is None:
            continue
        if last is not None and a[0] - last > 300:
            dive += 1
        last = a[0] + a[1]
        dt = b[0] - a[0]
        if la != "RC" or ea != "BP" or eb != "BP" or not 15 <= dt <= 120 or a[1] < 10 or a[3] < 8 or not .25 < a[2] < 3 or a[4] < 50 or not .35 < abs(a[6]) < 1.05:
            continue
        u = (a[4] - a[5]) / a[1] / math.sin(a[6])
        if .3 < u < 5:
            h = abs((b[7] - a[7] + 180) % 360 - 180) * math.cos(a[6])
            train.append((dive, a[6], a[4], math.log(dt), math.log(a[2]), math.log(u), math.log((h + 3) / dt)))
    x2 = xy = w = n = 0
    for i, p in enumerate(train):
        for q in train[i + 1:]:
            if q[0] != p[0]:
                break
            if abs(p[1] - q[1]) < .25 and abs(p[2] - q[2]) < 120 and abs(p[3] - q[3]) < .4 and abs(p[4] - q[4]) < .15 and abs(p[5] - q[5]) > .1:
                a, b = p[5] - q[5], p[6] - q[6]
                x2, xy, n, w = x2 + a * a, xy + a * b, n + 1, w + (a * b > 0)
    if n >= (5 if "--few" in sys.argv else 20):
        tags[tag] = xy / x2, w / n, n
m = [v[0] for v in tags.values()]
sd = math.sqrt(sum((x - sum(m) / len(m)) ** 2 for x in m) / max(len(m) - 1, 1))
print(f"{len(m)} tags, {sum(v[2] for v in tags.values())} pairs: slope of the turning on the speed {sum(m) / len(m):+.2f} (error {sd / math.sqrt(len(m)):.2f} over tags); the faster train turns more in {100 * sum(v[1] for v in tags.values()) / len(m):.0f}%")
print("   " + ", ".join(f"{t[2:]} {a:+.2f} ({n})" for t, (a, _, n) in tags.items()))
