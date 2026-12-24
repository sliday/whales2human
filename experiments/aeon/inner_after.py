"""Tried to break the common course inside the Gulf of Maine. After the score, no vote.    python3 inner_after.py inner-tracks.csv.gz inner-pace.csv

Score as in the plan: sum(cos * z1 * z2) / sum(|cos * z1 * z2|), z a drift of the bearing over its error. Whole weeks are drawn for the intervals."""
import csv
import sys

import numpy as np

import aeon as A
import far as F

M2 = 12.4206


def score(name, day, c, a, b):
    if len(day) < 3:
        return print(f"  {name:58s} {len(day)} pairs")
    n, m = c * a * b, abs(c * a * b)
    u, i = np.unique(day, return_inverse=True)
    q, w = A.interval(u, np.bincount(i, n), np.bincount(i, m))
    print(f"  {name:58s} {n.sum() / m.sum():+.2f} ({q[0]:+.2f} to {q[1]:+.2f})  {len(day)} pairs, {len(u)} station-days, {w} weeks")


def pairs(files):
    return F.pairs(files)


found = F.read(sys.argv[1])
files = found[0]
day, x = pairs(files)
c, a, b, p, q = x.T
site = np.array([d[:-8] for d in day])
gap = abs(F.turn(p - q))
print("SHARED COURSE, two whales of one recording, at least two minutes at once")
score("as planned", day, c, a, b)
for s in np.unique(site):
    score("  " + s, day[site == s], c[site == s], a[site == s], b[site == s])
    k = site != s
    score("  without " + s, day[k], c[k], a[k], b[k])
for lo in (20, 30, 45):
    score(f"{lo} degrees apart or more", *(v[gap >= lo] for v in (day, c, a, b)))
for lo in (1, 2):
    k = (abs(a) >= lo) & (abs(b) >= lo)
    score(f"both drifts {lo} errors or more", *(v[k] for v in (day, c, a, b)))
u, i = np.unique(day, return_inverse=True)
one = np.array([[(c * a * b)[i == n].sum() / abs(c * a * b)[i == n].sum()] for n in range(len(u))])[:, 0]
print(f"  every station-day once: {one.mean():+.2f}, above 0 on {(one > 0).sum()} of {len(u)} days")
drop = [(c * a * b)[i != n].sum() / abs(c * a * b)[i != n].sum() for n in range(len(u))]
print(f"  without any one station-day: {min(drop):+.2f} to {max(drop):+.2f}")
print("  vertical wrong by 10 degrees, six ways:", " ".join(f"{(y[:, 0] * y[:, 1] * y[:, 2]).sum() / abs(y[:, 0] * y[:, 1] * y[:, 2]).sum():+.2f}" for _, y in map(pairs, found[1:]) if len(y)))
real = {(r["recording"], int(r["whale"])) for r in csv.DictReader(open(sys.argv[2]))}
clean = {k: [w for n, w in enumerate(v) if (k[0], n) in real] for k, v in files.items()}                # pace.py leaves out trains that copy another one
d1, y = pairs(clean)
score("without echoes and trains with too few steady clicks", d1, *y.T[:3])
bend = np.array([abs(F.drift(w)[1]) for v in files.values() for w in v])
print(f"  middle drift {np.median(bend):.2f} degrees a minute")

print("WHALES OF DIFFERENT RECORDINGS, 12 degrees apart or more")
W = [(k[1], k[1][:-8] + k[0].split(".")[0], (np.datetime64(f"{k[0].split('.')[1][:4]}-{k[0].split('.')[1][4:6]}-{k[0].split('.')[1][6:8]}T{k[0].split('.')[1][9:11]}:{k[0].split('.')[1][11:13]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h"),
      w[:, 1].mean(), F.drift(w)[0]) for k, v in files.items() for w in v if len(w) >= 4]
D, U, H, B, Z = map(np.array, zip(*W))
i, j = np.nonzero((U[:, None] == U) & (H[:, None] > H) & (abs(F.turn(B[:, None] - B)) >= F.APART))
g, C = H[i] - H[j], np.cos(np.radians(B[i] - B[j]))
later_behind = F.turn(B[i] - B[j]) * Z[j] < 0
for name, k in (("up to 1.5 hours, later whale behind", (g < 1.5) & later_behind), ("up to 1.5 hours, later whale ahead, maybe the same", (g < 1.5) & ~later_behind),
                ("1.5 to 5 hours", (g >= 1.5) & (g < 5)), ("5 to 7.5 hours, the tide turned round", (g >= 5) & (g < 7.5)), ("11 to 14 hours, the tide back again", (g >= 11) & (g < 14)), ("1 to 3 days", (g >= 24) & (g < 72))):
    score(name, D[i[k]], C[k], Z[i[k]], Z[j[k]])
far = g >= 72
phase = abs((g / M2 + .5) % 1 - .5) * M2
for name, k in (("three days apart or more, same phase of the tide", far & (phase < 1.5)), ("three days apart or more, opposite phase", far & (phase > M2 / 2 - 1.5))):
    score(name, D[i[k]], C[k], Z[i[k]], Z[j[k]])
