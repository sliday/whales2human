"""Second count of the primary number. Plain Python, no NumPy, shares no code with rank.py.
python3 -I recount.py
"""
import csv, math, pathlib
from collections import defaultdict
from datetime import datetime
from statistics import median
D = pathlib.Path(__file__).resolve().parents[1] / "adeon"
deep = {"ble": 868, "wil": 460, "sav": 790}
rec = defaultdict(lambda: defaultdict(list)); info = {}
for r in csv.DictReader(open(D / "season-windows.csv")):
    n, s = r["recording"], r["station_day"]
    info[n] = s, datetime.strptime(n.split(".")[1][:15], "%Y%m%dT%H%M%S").timestamp() / 3600
    height = deep[s[:3]] - float(r["depth"])
    rec[n][r["whale"]].append((int(r["window"]), float(r["speed"]), float(r["error"]), float(r["bearing"]), math.sqrt(float(r["range"]) ** 2 + height ** 2)))


def course(tracks):
    xx = yy = 1.0; xy = bx = by = 0.0
    for t in tracks:
        for _, v, e, a, _ in t:
            w = 1 / (e * e + .49) / len(t); s, c = -math.sin(a), math.cos(a)
            xx += w * s * s; yy += w * c * c; xy += w * s * c; bx += w * v * s; by += w * v * c
    det = xx * yy - xy * xy
    return (yy * bx - xy * by) / det, (xx * by - xy * bx) / det


row = []
way = {}
for n in rec:
    near = [t for m in rec if m != n and info[m][0][:3] == info[n][0][:3] and abs(info[m][1] - info[n][1]) <= 1.5 for t in rec[m].values() if len(t) > 1]
    if len(near) > 1:
        way[n] = course(near)
for p in csv.DictReader(open(D / "season-pairs.csv")):
    n = p["recording"]
    if n not in way or p["whale_a"] not in rec[n] or p["whale_b"] not in rec[n]:
        continue
    a, b = ({t[0]: t for t in rec[n][p[k]]} for k in ("whale_a", "whale_b"))
    cx, cy = way[n]; turn = math.atan2(cy, cx)
    for m in a.keys() & b.keys():
        if a[m][4] <= 2500 and b[m][4] <= 2500:
            z = [(t[4] * math.cos(t[3] - turn), t[4] * math.sin(t[3] - turn)) for t in (a[m], b[m])]
            row.append((info[n][0], cx * cx + cy * cy, z))


def c2(p, q):
    x, y = p[0] - q[0], p[1] - q[1]
    return (x * x - y * y) / (x * x + y * y)


W = R = S = 0.0
for d, w, z in row:
    top = low = 0.0
    for d2, w2, z2 in row:
        if d2 != d and d2[:3] == d[:3]:
            top += w2 * sum(c2(p, q) for p in z for q in z2) / 4; low += w2
    if low:
        W += w; R += w * c2(*z); S += w * top / low
print(f"{len(row)} pair-minutes, {len({r[0] for r in row})} days: real {R / W:+.3f}, strangers {S / W:+.3f}, difference {(R - S) / W:+.3f}")
