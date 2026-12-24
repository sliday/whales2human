"""Second program, no shared code: pairs of near trains. Usage: check.py S299R_Supplement_data.csv"""
import csv
import math
import sys

rows = {}
with open(sys.argv[1]) as f:
    for x in csv.DictReader(f):
        rows.setdefault(x["ind"], []).append(x)
res = {}
for tag, v in rows.items():
    z = []
    for x in v:
        try:
            z.append((float(x["sfromtot"]), float(x["duration"]), x["label"], x["ExposureType"], float(x["ClickN"]), float(x["ICI_med"]), float(x["depth_first"]), float(x["depth_last"]), float(x["pitch_mean"])))
        except ValueError:
            continue
    z.sort()
    dives, last = [[]], None
    for x in z:
        if last is not None and x[0] - last > 300:
            dives.append([])
        dives[-1].append(x)
        last = x[0] + x[1]
    win = tot = 0
    size = []
    for d in dives:
        if not d:
            continue
        top = max(x[7] for x in d)
        t = [x for x in d if x[2] == "RC" and x[3] == "BP" and x[4] >= 8 and .25 < x[5] < 3 and min(x[6], x[7]) > .7 * top]
        for i, a in enumerate(t):
            for b in t[i + 1:]:
                if b[0] - a[0] > 400:
                    break
                if abs(a[6] + a[7] - b[6] - b[7]) < 100 and abs(a[8] - b[8]) > math.pi / 12 and a[5] != b[5]:
                    lo, hi = (a, b) if a[8] < b[8] else (b, a)
                    tot += 1
                    win += lo[5] > hi[5]
                    size.append(math.log(hi[5] / lo[5]) / (math.sin(hi[8]) - math.sin(lo[8])))
    if tot >= 40:
        size.sort()
        res[tag] = win / tot, tot, size[len(size) // 2]
m = [r[0] for r in res.values()]
up, n = sum(x > .5 for x in m), len(m)
p = sum(math.comb(n, k) for k in range(up, n + 1)) / 2 ** n
print(f"{n} tags, {sum(r[1] for r in res.values())} pairs: the train that points lower has the longer gap in {100 * sum(m) / n:.1f}%, over half on {up}, one-sided sign test p {p:.4f}; median change from level to straight up {100 * sorted(r[2] for r in res.values())[n // 2]:+.0f}%")
print("   " + ", ".join(f"{t[2:]} {100 * a:.0f} ({b})" for t, (a, b, _) in res.items()))
