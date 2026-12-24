"""Second count of the key W01 and W04 numbers. Shares no code with readers.py, w01.py or w04.py.
Padded arrays and masks instead of row dictionaries, dates ranked with whole-table products.
python -I check.py DATA"""
import csv, sys
from datetime import date, timedelta
from itertools import product
import numpy as np

root = sys.argv[1]
W = 45


def pad(rows):
    m = np.zeros((len(rows), W))
    for i, r in enumerate(rows):
        m[i, :len(r)] = r
    return m


def read(path, day, keep=lambda r: True):
    days, rows, extra = [], [], []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if keep(r):
                v = [float(r.get(f"ICI{i}") or 0) for i in range(1, 41)]
                days.append(day(r)); rows.append(v); extra.append(r)
    m = pad(rows)
    m[np.cumsum(m <= 0, 1) > 0] = 0
    return np.array(days), m, extra


Y = {"061": 2015, "078": 2015, "085": 2015, "090": 2015, "106": 2014, "114": 2014, "119": 2014}
s01 = read(f"{root}/S01/sperm-whale-dialogues.csv", lambda r: str(date(Y[r["REC"][2:5]], 1, 1) + timedelta(int(r["REC"][2:5]) - 1)), lambda r: r["REC"][2:5] in Y)
tag = np.array([r["REC"][:6] for r in s01[2]])
n = (s01[1] > 0).sum(1)
ok = np.array([int(r["nClicks"]) for r in s01[2]]) == n + 1
drop = np.zeros(len(n), bool)
for i in range(len(n)):
    same = (s01[0][:i] == s01[0][i]) & (n[:i] == n[i]) & (tag[:i] != tag[i]) & ~drop[:i]
    drop[i] = bool((np.abs(s01[1][:i][same] - s01[1][i]).max(1) < .002).any()) if same.any() else False
dom = (s01[0][~drop & ok], s01[1][~drop & ok])
pac = read(f"{root}/S02/pacific_coda_data.csv", lambda r: r["date"])
bir = read(f"{root}/S05/Haifa_annotations.csv", lambda r: "2023-07-08")
gal = read(f"{root}/S03/codasp.galapagos.20260423.csv", lambda r: r["date"])
old = read(f"{root}/S01/DominicaCodas.csv", lambda r: r["Date"].replace("-", "/").split("/")[2] + r["Date"][:5], lambda r: 2005 <= int(r["Date"].replace("-", "/").split("/")[2]) <= 2012)


def exact(diff):
    d = np.array([x for x in diff if abs(x) > 1e-9])
    if len(d) > 16:
        return float("nan")
    s = np.array(list(product((-1, 1), repeat=len(d)))) @ d
    return float((np.abs(s) >= abs(d.sum()) - 1e-9).mean())


def closing(name, days, m):
    n = (m > 0).sum(1)
    k = np.where(m[:, 1] > m[:, 0], 1, 0)
    slow = m[np.arange(len(m)), k] >= .1 - 1e-10
    pace = np.array([np.median(r[a + 1:a + 7]) if s else np.median(r[:6]) for r, a, s in zip(m, k, slow)])
    e = (n >= 8) & (np.where(m[:, :8] > 0, m[:, :8], 9).min(1) >= .015 - 1e-8) & (m[:, :2].max(1) <= .23 + 1e-7) & (pace >= .03) & (pace <= .06)
    d, m, n, pace = days[e], m[e], n[e], pace[e]
    late = np.where((m >= .1) & (np.arange(W) >= 7), np.arange(W), 99).min(1)
    fire = late < 99
    left = n - late - 1
    hit = fire & (left <= 2)
    # Counting alone: every other same-date call that also has this click, whatever its gaps were.
    res = {}
    for i in np.flatnonzero(fire):
        q = (d == d[i]) & (n > late[i]) & (np.arange(len(n)) != i)
        if q.any():
            o, x, c = res.get(d[i], (0, 0., 0))
            res[d[i]] = (o + hit[i], x + np.mean(n[q] - late[i] - 1 <= 2), c + 1)
    v = np.array(list(res.values())) if res else np.zeros((1, 3))
    print(f"W01 {name}: eligible {e.sum()} forecasts {fire.sum()} right {hit.sum()} | base at click nine {np.mean(n - 8 <= 2):.3f} | counting alone {int(v[:,0].sum())}/{int(v[:,2].sum())} vs {v[:,1].sum():.2f}, dates {len(res)}, exact p {exact(v[:,0]-v[:,1]):.4f}")
    return res


a = closing("dominica", *dom); b = closing("birth", *bir[:2]); p = closing("pacific", *pac[:2]); closing("galapagos", *gal[:2])
runs, last = [], None
for x in sorted(p):
    y, mo, da = map(int, x.split("-")); t = date(y, mo, da)
    if last is None or (t - last).days > 3:
        runs.append([0, 0., 0])
    runs[-1] = [u + w for u, w in zip(runs[-1], p[x])]; last = t
v = np.array(runs)
print(f"   pacific, dates within three days merged: {len(v)} encounters, {int((v[:,0]-v[:,1] > 1e-9).sum())} up, {int((v[:,0]-v[:,1] < -1e-9).sum())} down, exact p {exact(v[:,0]-v[:,1]):.4f}, without the largest {np.sort(v[:,0]-v[:,1])[:-1].sum():+.2f}")


def fourth(name, days, m):
    n = (m > 0).sum(1)
    e = (n >= 3) & (m[:, :2].min(1) >= .22) & (m[:, 2] >= .015) & (m[:, 2] < .16)
    d, g, hit = days[e], m[e], n[e] >= 6
    sharp = 6 * g[:, 2] < g[:, 0] + g[:, 1]
    L = np.log(g[:, :2])
    diff = np.abs(L[:, None] - L[None])
    allowed = (diff.max(2) <= np.log(1.15) + 1e-12) & (d[:, None] == d[None]) & ~sharp[None]
    cost = np.where(allowed, (diff ** 2).sum(2), np.inf)
    o = x = c = 0
    for i in np.flatnonzero(sharp & allowed.any(1)):
        near = np.argsort(cost[i], kind="stable")[:min(3, allowed[i].sum())]
        o += hit[i]; x += hit[near].mean(); c += 1
    print(f"W04 {name}: sharp {hit[sharp].sum()}/{sharp.sum()} mild {hit[~sharp].sum()}/{(~sharp).sum()} matched {o}/{c} vs {x:.2f}")


for q in (("dominica", *dom), ("birth", *bir[:2]), ("older", *old[:2]), ("pacific", *pac[:2]), ("galapagos", *gal[:2])):
    fourth(*q)
