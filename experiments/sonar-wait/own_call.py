"""Chosen after the score. Does a whale's own coda go with an earlier start of its sonar, or is that an artefact? own_call.py DATA"""
import sys

import numpy as np

import sonar_wait as m

D, rng = m.load(sys.argv[1]), np.random.default_rng(6)


def details():
    """per dive: tag, start after 10 m, other called, wearer called, depth at 60 s, depth at the start, second it passes 50 m, start of dive, last own coda before the sonar"""
    out = []
    for tag, (z, c, k) in sorted(D.items()):
        mine = [r for r in m.dives({tag: (z, c, k)})]
        if not mine:
            continue
        s = k[:, 0].copy()
        if tag == "sw091a":
            s[s > 6432] -= 11.23
        on = s[:-4][s[4:] - s[:-4] <= 10]
        e = np.flatnonzero(np.diff(np.r_[0, (z >= 10).astype(int), 0]))
        n = 0
        for a, b in zip(e[::2], e[1::2]):
            if a == 0 or b >= len(z) or z[a:b].max() < 200:
                continue
            f = on[(on >= a) & (on < b)]
            if len(f) and f[0] - a <= m.L:
                continue
            r = mine[n]
            n += 1
            own = c[(c[:, 1] == 1) & (c[:, 0] >= a) & (c[:, 0] < a + r[1] + 30), 0]
            out.append((*r, z[min(int(a + r[1]), len(z) - 1)], int(np.argmax(z[a:b] >= 50)), a, own, a + r[1]))
        assert n == len(mine)
    return out


R = details()


def show(name, rows, y=lambda r: r[1], strata=(0,), adjust=True, unit="s"):
    t = m.Test([(r[0], y(r), *r[2:5]) for r in rows], 3, strata, adjust)
    if not t.g:
        return print(f"   {name}: no stratum")
    real, null, _ = t.run(rng)
    p = min(1, 2 * (1 + min((null <= real + 1e-9).sum(), (null >= real - 1e-9).sum())) / (len(null) + 1))
    print(f"   {name}: {t.size()}; {real:+.0f} {unit}, two-sided p {p:.4f}")


print("the wearer's own coda in the first 60 s of a dive and its sonar")
show("start after 10 m", R)
show("the same, without depth at 60 s", R, adjust=False)
show("the same, without starts that were capped", [r for r in R if r[1] < m.CAP])
show("depth at the start", R, lambda r: r[5], unit="m")
show("depth at the start, without depth at 60 s", R, lambda r: r[5], adjust=False, unit="m")
show("start after passing 50 m", R, lambda r: r[1] - r[6])
show("start after passing 50 m, without depth at 60 s", R, lambda r: r[1] - r[6], adjust=False)
show("second it passes 50 m", R, lambda r: r[6], adjust=False)
show("depth at 60 s", R, lambda r: r[4], adjust=False, unit="m")
called = [r for r in R if r[3]]
print(f"   is a coda mistaken for sonar? own coda within 5 s of the start in {sum(bool((abs(r[8] - r[9]) <= 5).any()) for r in called)} of {len(called)} dives with an own coda")
own = [(c[c[:, 1] == 1, 0], k[:, 0]) for z, c, k in D.values()]
print(f"   own codas with a listed click within 0.05 s of the first click: {sum((abs(k[np.clip(np.searchsorted(k, a), 0, len(k) - 1)] - a) < .05).sum() for a, k in own if len(k))} of {sum(len(a) for a, k in own if len(k))}")
show("both neighbours: start less the mean of the dives before and after", [(*r[:1], r[1] - np.mean([q[1] for q in (R[i - 1], R[i + 1]) if q[0] == r[0]]), *r[2:]) for i, r in enumerate(R[:-1]) if i and r[0] in (R[i - 1][0], R[i + 1][0])])
for d in sorted({r[0][:-1] for r in R}):
    show(f"without {d}", [r for r in R if r[0][:-1] != d])
print("by tag: median start after an own coda, and without one")
for t in sorted({r[0] for r in called}):
    a, b = [r[1] for r in called if r[0] == t], [r[1] for r in R if r[0] == t and not r[3]]
    print(f"   {t}: {np.median(a):.0f} ({len(a)}) against", f"{np.median(b):.0f} ({len(b)})" if b else "none")
