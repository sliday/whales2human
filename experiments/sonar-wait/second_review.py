"""Written after @YevgeniyMovsesov's recount of #1623: the clock of 091a, and the tag whose sonar is often on early. second_review.py DATA"""
import sys

import numpy as np

import sonar_wait as m

SKIP, LOST = 6432, 11.23
D = m.load(sys.argv[1])


def show(name, rows):
    print(f"   {name}: {len(rows)} dives")
    for title, strata in (("same tag", (0,)), ("same tag and own calling", (0, 3))):
        t, rng = m.Test(rows, 2, strata), np.random.default_rng(7)
        real, _, p = t.run(rng)
        print(f"      another whale, {title}: {t.size()}; {real:+.1f} s ({'{:+d} to {:+d}'.format(*t.bounds(rng))}), later p {p:.4f}")


def offset(x, y, about, tol):
    """seconds to add to y so that most of x is met within tol, and how many are; median over the other offsets"""
    tried = np.arange(about - 20, about + 20, tol)
    met = []
    for o in tried:
        j = np.clip(np.searchsorted(y, x - o), 1, len(y) - 1)
        met.append(np.sum(np.minimum(abs(y[j] + o - x), abs(y[j - 1] + o - x)) < tol / 2))
    return tried[np.argmax(met)], max(met), np.median(met)


print("1. the clock of 091a")
(z, c, k), (zb, cb, kb) = D["sw091a"], D["sw091b"]
s, listed = k.T
second = np.arange(len(z))
for name, part in (("before", s <= SKIP), ("after", s > SKIP)):
    print(f"   depth listed with the clicks {name} {SKIP} s, against pressure at the same second {np.median(abs(np.interp(s[part], second, z) - listed[part])):.2f} m, {LOST} s earlier {np.median(abs(np.interp(s[part] - LOST, second, z) - listed[part])):.2f} m")
step = abs(np.diff(z))
print(f"   largest step in pressure from one second to the next below 20 m: {step[(z[:-1] > 20)].max():.1f} m at {np.flatnonzero(z[:-1] > 20)[step[z[:-1] > 20].argmax()]} s, elsewhere at most {np.sort(step[z[:-1] > 20])[-2]:.1f} m")
for name, x, y, tol in (("codas", c[:, 0], cb[:, 0], .1), ("clicks", s, kb[:, 0], .01)):
    o, n, usual = offset(np.sort(x[x > SKIP]), np.sort(y), 2005, tol)
    print(f"   {name} of both tags after {SKIP} s coincide when 091a is {o:.2f} s ahead of 091b: {n} of them, {usual:.0f} at the usual wrong offset")
late = np.where(s > SKIP, s + LOST, s)                         # dives() takes the seconds off again
moved = {**D, "sw091a": (z, c, np.c_[late, np.interp(late, second, z)])}               # and must not drop the tag for its depth
rows, plain = m.dives(D), m.dives(moved)
assert len(rows) == len(plain) == 114
mine, other = ([r for r in R if r[0] == "sw091a"] for R in (rows, plain))
print(f"   091a: {len(mine)} dives, {sum(r[2] for r in mine)} after another whale's coda; start of sonar without the shift later by {', '.join(f'{b[1] - a[1]:.0f}' for a, b in zip(mine, other))} s")
print("2. the score")
show("as scored", rows)
show("without the shift on 091a", plain)
show("without 091a", [r for r in rows if r[0] != "sw091a"])
print("3. dives with sonar on by 60 s")
total = {}
for tag, (z, c, k) in sorted(D.items()):
    n = len([r for r in rows if r[0] == tag])
    if not n:
        continue
    s = k[:, 0] - np.where((tag == "sw091a") & (k[:, 0] > SKIP), LOST, 0)
    on = s[:-4][s[4:] - s[:-4] <= m.RUN[1]]
    e = np.flatnonzero(np.diff(np.r_[0, (z >= m.SURFACE).astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        f = on[(on >= a) & (on < b)]
        if a and b < len(z) and z[a:b].max() >= m.DEEP and len(f) and f[0] - a <= m.L:
            before = np.sum((s >= a - 60) & (s < a))
            called = ((c[:, 0] >= a) & (c[:, 0] < a + m.L) & (c[:, 1] == 0)).any()
            total.setdefault(tag, []).append(f"{f[0] - a:.0f} s after 10 m at {z[int(f[0])]:.0f} m, {before} clicks listed in the minute before the dive" + (", another whale's coda" if called else ""))
for tag, v in total.items():
    print(f"   {tag}: {len(v)} of {len(v) + sum(r[0] == tag for r in rows)}")
    for x in v:
        print("     ", x)
b = [r for r in rows if r[0] == "sw106b"]
print(f"   106b keeps {len(b)} dives, {sum(r[2] for r in b)} after another whale's coda, starts {', '.join(f'{r[1]:.0f}' for r in b)} s")
show("without 106b", [r for r in rows if r[0] != "sw106b"])
