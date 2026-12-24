"""A second count that shares no code with far_depth.py. python recount.py GOC"""
import csv, io, math, random, sys, zipfile
from datetime import datetime, timezone

IDS = ["4400829", "4405883", "4405910", "4405922", "4405963"]
T0 = datetime(2007, 4, 3, tzinfo=timezone.utc).timestamp()
sec = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc).timestamp()
rec = {w: [] for w in IDS}
z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip")
name = [n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n][0]
rows = csv.reader(io.TextIOWrapper(z.open(name)))
h = next(rows); a, b, c = h.index("individual-local-identifier"), h.index("timestamp"), h.index("bar:barometric-depth")
for r in rows:
    if r[a] in rec and r[b] >= "2007-04-02 12": rec[r[a]].append((r[b], -float(r[c])))
dive = {}
for w, v in rec.items():
    out, run = [], []
    for k, (t, d) in enumerate(v + [("", 0.)]):
        if d >= 10: run.append((k, d))
        elif run:
            deep = max(q for _, q in run)
            if run[0][0] > 60 and k < len(v) and deep >= 200:
                low = sorted(q for _, q in run if q >= .8 * deep); m = len(low)
                s = sec(v[run[0][0]][0])
                if s >= T0: out.append((s, sec(v[run[-1][0]][0]) + 1, math.log((low[(m - 1) // 2] + low[m // 2]) / 2)))
            run = []
    dive[w] = out
fix = {w: [] for w in IDS}
for r in csv.DictReader(open(sys.argv[1] + "/gps.csv")):
    w = r["individual-local-identifier"]
    if w in fix and r["location-lat"]: fix[w].append((sec(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])))
def where(w, t):
    f = sorted(fix[w])
    for p, q in zip(f, f[1:]):
        if p[0] < t <= q[0] and q[0] - p[0] <= 14400:
            u = (t - p[0]) / (q[0] - p[0]); return p[1] + u * (q[1] - p[1]), p[2] + u * (q[2] - p[2])
def km(p, q):
    r = math.radians; x = math.sin(r(q[0] - p[0]) / 2) ** 2 + math.cos(r(p[0])) * math.cos(r(q[0])) * math.sin(r(q[1] - p[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
case = []
for n, x in enumerate(IDS):
    for y in IDS[n + 1:]:
        share = lambda p, q: (min(p[1], q[1]) - max(p[0], q[0])) / min(p[1] - p[0], q[1] - q[0])
        best = lambda p, L: max(range(len(L)), key=lambda k: share(p, L[k]))
        for i, p in enumerate(dive[x]):
            j = best(p, dive[y]); q = dive[y][j]
            if share(p, q) >= .5 and best(q, dive[x]) == i:
                t = (max(p[0], q[0]) + min(p[1], q[1])) / 2; u, v = where(x, t), where(y, t)
                if u and v: case.append((x, i, y, j, km(u, v)))
def score(C, D):
    s = []
    for x, i, y, j, _ in C:
        side = [abs(D[x][k] - D[y][l]) for k, l in ((i, j - 1), (i, j + 1), (i - 1, j), (i + 1, j)) if 0 <= k < len(D[x]) and 0 <= l < len(D[y])]
        if side: s.append(abs(D[x][i] - D[y][j]) - sum(side) / len(side))
    return sum(s) / len(s)
random.seed(8); D = {w: [q[2] for q in v] for w, v in dive.items()}
for lo, hi in ((3, 20), (20, 1e9)):
    C = [q for q in case if lo <= q[4] < hi]; real = score(C, D); n = 0
    for _ in range(4999):
        S = {}
        for w, v in D.items(): k = random.randrange(len(v)); S[w] = v[k:] + v[:k]
        n += score(C, S) <= real + 1e-12
    print(f"{lo} km and more: {len(C)} cases, score {real:+.4f}, p {(1 + n) / 5000:.4f}")
