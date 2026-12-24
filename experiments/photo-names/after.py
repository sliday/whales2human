#!/usr/bin/env python3
"""Checks chosen AFTER the score. Run with -I: after.py IPI_dataset.xlsx PHOTOS.xlsx S19A.csv"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import names as N

clicks, photos = N.read_clicks(sys.argv[1]), N.read_photos(sys.argv[2])
named, _ = N.join(clicks, photos)
rows = N.cases(clicks, named)
des = N.Design(rows)
val = np.array([r[3] for r in rows])
rng = np.random.default_rng(7)

print("1. Middle interval of each whale, all its files")
by = collections.defaultdict(list)
for r in rows:
    by[(r[0], r[1])].append(r[3])
for f in sorted({k[0] for k in by}):
    ref = {k[1]: round(float(np.median(v)), 3) for k, v in by.items() if k[0] == f}
    x = sorted(ref.items(), key=lambda a: a[1])
    d = [abs(a[1] - b[1]) for i, a in enumerate(x) for b in x[i + 1:]]
    lone = sum(min(abs(a[1] - b[1]) for b in x if b is not a) >= .1 for a in x)
    print(f, x, "| spread (SD) %.3f" % np.std([a[1] for a in x], ddof=1), "| pairs at least 0.1 ms apart", sum(z >= .1 for z in d), "of", len(d),
          "| whales at least 0.1 ms from every other", lone, "of", len(x))
sd = np.sqrt(np.mean([np.var([np.median(v) for k, v in by.items() if k[0] == f], ddof=1) for f in {k[0] for k in by}]))
print("spread inside a family, all families together: %.3f ms (the plan assumed 0.27)" % sd)

print("2. What the planned test does if whales are as alike as here")
n = int(sys.argv[4]) if len(sys.argv) > 4 else 200
obs = des.share(val)[0]
for name, w in (("tight, spread 0.27 as planned", (.27, .03, .02, 0, .10)), ("tight, spread %.2f" % sd, (sd, .03, .02, 0, .10)),
                ("tight, no bad readings, spread %.2f" % sd, (sd, .03, .02, 0, 0)), ("loose 0.10, spread 0.27", (.27, .03, .10, 0, .10))):
    s, p = [], []
    for _ in range(n):
        v = N.made_up(des, rng, *w)
        r = N.verdict(des, v, rng, 199, 20); s.append(r["share"]); p.append(r["p"])
    print(f"{name:42s} named right {np.mean(s):.2f} | at most {obs:.2f} in {np.mean(np.array(s) <= obs + 1e-9):.3f} | MARK {np.mean(np.array(p) <= .02):.3f}", flush=True)

print("3. Leave one whale out as a test case")
for w in sorted({r[1] for r in rows}):
    o = [(b, x) for b, x in zip(des.block, des.outcome(val)) if b[1] != w and not np.isnan(x[0])]
    d = collections.defaultdict(list)
    for b, x in o:
        d[b].append(x[0])
    print(w, "share", round(float(np.mean([np.mean(x) for x in d.values()])), 3), "of", len(d), "whale-days")


def line(lab, rr):
    d = N.Design(rr); v = np.array([r[3] for r in rr])
    o = [x for x in d.outcome(v) if not np.isnan(x[0])]
    if len(o) < 5:
        print(f"{lab:52s} scored {len(o):2d}, too few"); return
    r = N.verdict(d, v, rng, 999, 500)
    print(f"{lab:52s} scored {len(o):2d} right {r['share']:.2f} shuffled {r['shuffled']:.2f} p {r['p']:.3f} error {r['error']:.3f}", dict(collections.Counter(x[3] for x in o)))


print("4. Other ways to read a file or to choose files")
line("as planned", rows)
line("only files between 2.6 and 3.7 ms", [r for r in rows if 2.6 <= r[3] <= 3.7])
line("median instead of mode", [(r[0], r[1], r[2], float(np.nanmedian(np.where((clicks[(r[0], r[4])][:, 1] >= 2) & (clicks[(r[0], r[4])][:, 1] <= 6), clicks[(r[0], r[4])][:, 1], np.nan))), r[4]) for r in rows])
for a, b, lab in ((-240, 0, "tail before the file starts"), (0, 240, "tail after the file starts")):
    keep = []
    for r in rows:
        s = N.start_time(r[4]); t = s + N.dt.timedelta(minutes=N.SHIFT_MIN[s.year])
        z = max((x[0] - t).total_seconds() for x in photos[t.date()] if x[1] == r[1] and abs((x[0] - t).total_seconds()) <= N.NEAR)
        if a <= z < b or (b == 240 and z >= 0):
            keep.append(r)
    line(lab, keep)
lone = []
for r in rows:
    s = N.start_time(r[4]); t = s + N.dt.timedelta(minutes=N.SHIFT_MIN[s.year])
    if all(x[1] == r[1] or abs((x[0] - t).total_seconds()) > 900 for x in photos[t.date()]):
        lone.append(r)
line("no other tail photographed within 15 min", lone)

print("5. How spread the halves of one file are against two days of one whale")
h, e = [], []
for r, o in zip(rows, des.outcome(val)):
    x = clicks[(r[0], r[4])][:, 1]; x = x[(x >= N.LO) & (x <= N.HI)]; k = len(x) // 2
    h.append(abs(N.mode(x[:k])[0] - N.mode(x[k:])[0]))
pair = [abs(a[3] - b[3]) for i, a in enumerate(rows) for b in rows[i + 1:] if a[:2] == b[:2] and a[2] != b[2]]
other = [abs(a[3] - b[3]) for i, a in enumerate(rows) for b in rows[i + 1:] if a[0] == b[0] and a[1] != b[1] and a[2] != b[2]]
for lab, x in (("two halves of one file", h), ("two days, same whale", pair), ("two days, two whales of a family", other)):
    print(f"{lab:36s} n {len(x):3d} middle {np.median(x):.3f} within .05 {np.mean(np.array(x) <= .0501):.2f} within .10 {np.mean(np.array(x) <= .1001):.2f}")

print("6. The published rule, only against whales with a tail photographed on the same day")
c = collections.Counter()
for r in rows:
    seen = {x[1] for x in photos[r[2]]}
    ref = collections.defaultdict(list)
    for q in rows:
        if q[0] == r[0] and q[2] != r[2] and q[1] in seen:
            ref[q[1]].append(q[3])
    if r[1] in ref and len(ref) > 1:
        d = sorted((abs(r[3] - np.median(v)), w) for w, v in ref.items())
        c["refused" if d[0][0] > .05 + 1e-9 or d[1][0] < .1 - 1e-9 else "right" if d[0][1] == r[1] else "wrong"] += 1
print(dict(c))
print("7. Right by family and year (dives)")
c = collections.defaultdict(list)
for r, o in zip(rows, des.outcome(val)):
    if not np.isnan(o[0]):
        c[(r[0], r[2].year)].append(o[0])
print({k: f"{sum(v):g} of {len(v)}" for k, v in sorted(c.items())})
print("8. Jocasta (5987): every named file, gate or not. Her codas on two tags: 3.46 ms (2014), 3.49 ms (2016)")
# The delay after the photograph is not printed: with the photograph's time it would give back a click time of S120, which states no terms.
for k, (w, d, _) in sorted(named.items(), key=lambda a: a[1][1]):
    if w == "5987":
        m, n_, conc = N.mode(clicks[k][:, 1]); print(d, k[1], "mode %.3f clicks %d share near the mode %.2f" % (m, n_, conc))
