"""Checks chosen after the score.    python -I after.py INPUTS"""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_gain as c  # noqa: E402

planned = c.from_depth


def aligned(name, group, t, z):
    """The planned program cut each record into minutes from its own first second, so the minutes of two whales could lie up to 59 s
    apart. Here every record begins on a whole minute of the common clock."""
    s = np.round(t).astype(int)
    k = np.flatnonzero(s % 60 == 0)[0]
    return planned(name, group, t[k:], np.asarray(z)[k:])


c.from_depth = aligned
W = c.load(sys.argv[1])
print("0. The planned score with the minutes of all whales on one clock (corrects a fault of the planned program)\n" + c.HEAD)
rng = np.random.default_rng(c.SEED)
T = c.Table(W)
r = c.rule(T, rng)
c.line("PLANNED SCORE, corrected", r)
few = dict(draws=199, boot=4000)
c.line("after a companion came up", c.rule(T, rng, keep=lambda T, R, K: K == 1, **few))
c.line("after a companion went down", c.rule(T, rng, keep=lambda T, R, K: K == 0, **few))
c.line("companions within 5 km", c.rule(T, rng, km=5.0, **few))
c.line("told three minutes later", c.rule(T, rng, wait=3, **few))
c.line("time turned round", c.rule(c.Table(c.backwards(W)), rng, **few))
for n, f in (("Dominica", "dom"), ("Gulf of California", "gul"), ("Bahamas", "bah")):
    c.line("cases of " + n, c.rule(T, rng, keep=lambda T, R, K, f=f: np.char.startswith(T.group[R].astype(str), f), **few))
R, K, J, y, p0, p1, _ = r["raw"]
block, enc = T.date[R], T.group[R].astype(str)
season = np.where(enc == "gulf07", np.where(np.array([W[i].t0 for i in T.i[R]]) * 60 + T.m[R] * 60 < 1175472000, "gulf, March", "gulf, April"), np.where(np.char.startswith(enc, "dom"), "Dominica", "Bahamas"))

print("1. How often it followed, in points above its own forecast, less the same for moved companions (whole dates redrawn)")
moved = [c.cases(T, c.shifts(W, rng)) for _ in range(199)]
def points(name, keep, keepm):
    d = T.dates
    n, s = np.bincount(block[keep], minlength=d), np.bincount(block[keep], (y - p0)[keep], d)
    N, S = np.zeros(d), np.zeros(d)
    null = []
    for RR, KK, _ in moved:
        k = keepm(RR, KK)
        a, b = np.bincount(T.date[RR[k]], minlength=d), np.bincount(T.date[RR[k]], (T.y - T.p0)[RR[k]], d)
        N, S = N + a / 199, S + b / 199
        null.append(b.sum() / max(a.sum(), 1))
    C = rng.integers(0, d, (4000, d))
    with np.errstate(invalid="ignore", divide="ignore"):
        g = 100 * (s[C].sum(1) / n[C].sum(1) - S[C].sum(1) / N[C].sum(1))
    v = s.sum() / n.sum()
    print(f"  {name:36s} {n.sum():5d} cases  followed {100 * y[keep].mean():5.1f}%  own {100 * p0[keep].mean():5.1f}%  above moved {100 * (v - np.mean(null)):+5.1f} points ({np.nanpercentile(g, 2.5):+.1f} to {np.nanpercentile(g, 97.5):+.1f})  p two-sided {min(1, 2 * min(np.mean(np.array(null) >= v), np.mean(np.array(null) <= v)) + 1 / 200):.3f}")
sea = lambda RR: np.where(T.group[RR] == "gulf07", np.where(np.array([W[i].t0 for i in T.i[RR]]) * 60 + T.m[RR] * 60 < 1175472000, "gulf, March", "gulf, April"), np.where(np.char.startswith(T.group[RR].astype(str), "dom"), "Dominica", "Bahamas"))
for s, n in ((1, "came up"), (0, "went down")):
    points("companion " + n, K == s, lambda RR, KK: KK == s)
    for q in ("gulf, March", "gulf, April", "Dominica", "Bahamas"):
        if ((K == s) & (season == q)).sum() >= 5:
            points(f"  {n}, {q}", (K == s) & (season == q), lambda RR, KK: (KK == s) & (sea(RR) == q))

print("2. Whales that went before the forecast was made: between the companion's move and the next whole minute, and one minute more")
def prompt(shift=None):
    out = collections.Counter()
    for i, a in enumerate(W):
        for j in T.mate[i]:
            b = W[j]
            for s in (1, 0):
                e = np.flatnonzero((b.down[1:] == 1 - s) & (b.down[:-1] == s)) + 1
                m = e + b.t0 - a.t0 - (0 if shift is None else int(shift[j]))
                m = m[(m >= 2) & (m < len(a.down))]
                m = m[c.near(a, b, m, np.clip(m + a.t0 - b.t0, 0, len(b.down) - 1))]
                out[s, "same minute"] += int(((a.down[m - 1] == s) & (a.down[m] == 1 - s)).sum())
                out[s, "next minute"] += int(((a.down[m - 1] == s) & (a.down[m] == s) & (a.down[np.minimum(m + 1, len(a.down) - 1)] == 1 - s)).sum())
    return out
real, M = prompt(), [prompt(c.shifts(W, rng)) for _ in range(199)]
for k in sorted(real):
    v = np.array([m[k] for m in M])
    print(f"  companion {'came up' if k[0] else 'went down':10s} this whale did so in the {k[1]}: {real[k]:3d}, moved companions {v.mean():5.1f} (95% of draws {np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f}), p {(1 + (v >= real[k]).sum()) / 200:.3f}")

print("   The same to the second: how long after a companion this whale went, if it had not gone before it (Gulf and Dominica)")
def lags(shift=None):
    out = {0: [], 1: []}
    for i, a in enumerate(W):
        if a.group.startswith("bah"):
            continue
        go = {0: np.sort([e - n for e, n in a.dives]) + a.t0, 1: np.sort([e for e, _ in a.dives]) + a.t0}
        for j in T.mate[i]:
            b = W[j]
            for s in (0, 1):
                for t in np.array([(e if s else e - n) for e, n in b.dives]) + b.t0 - (0 if shift is None else shift[j]):
                    m = int(np.floor(t - a.t0))
                    if 1 <= m < len(a.down) - 11 and c.near(a, b, np.array([m]), np.clip(np.array([m + a.t0 - b.t0]), 0, len(b.down) - 1))[0]:
                        later = go[s][go[s] >= t]
                        other = go[1 - s][go[1 - s] >= t]
                        if len(later) and (not len(other) or later[0] < other[0]) and not np.isnan(a.down[m:m + 11]).any():
                            out[s].append(later[0] - t)
    return {s: np.array(v) for s, v in out.items()}
real, M = lags(), [lags(c.shifts(W, rng)) for _ in range(199)]
for s in (1, 0):
    n = len(real[s])
    print(f"  companion {'came up' if s else 'went down'}: {n} chances")
    for lo, hi in ((0, 1 / 6), (1 / 6, 1), (1, 2), (2, 5), (5, 10)):
        v = np.array([((m[s] >= lo) & (m[s] < hi)).mean() for m in M]) * n
        x = ((real[s] >= lo) & (real[s] < hi)).sum()
        print(f"    after {lo * 60:4.0f} to {hi * 60:4.0f} s: {x:3d}, moved companions {v.mean():5.1f} ({np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f})")

print("3. The planned gain with whole encounters redrawn (11, the Gulf as two)")
A, m = r["sums"], r["moved sums"]
names = np.unique(T.block)
g = np.array([("gulf March" if int(b.split()[1]) < 13605 else "gulf April") if b.startswith("gulf") else b.split()[0] for b in names])
u = np.unique(g)
B = np.stack([[A[1][g == q].sum(), A[0][g == q].sum(), m[1][g == q].sum(), m[0][g == q].sum()] for q in u], 1)
C = rng.integers(0, len(u), (10000, len(u)))
x = 100 * (B[0][C].sum(1) / B[1][C].sum(1) - B[2][C].sum(1) / B[3][C].sum(1))
print(f"  {len(u)} encounters: {r['gain']:+.1f} ({np.percentile(x, 2.5):+.1f} to {np.percentile(x, 97.5):+.1f})")
for q in u:
    k = u != q
    print(f"    without {q:12s} {100 * (B[0][k].sum() / B[1][k].sum() - B[2][k].sum() / B[3][k].sum()):+.1f}")

print("4. Another line between deep and other dives" + "\n" + c.HEAD)
for deep in (100.0, 300.0):
    c.DEEP = deep
    c.line(f"deep dives pass {deep:.0f} m", c.rule(c.Table(c.load(sys.argv[1])), rng, 199, 4000))
c.DEEP = 200.0

print("5. Is the own forecast honest at these moments? Said against happened, all cases")
for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
    k = (p0 >= lo) & (p0 < hi)
    print(f"  said {100 * p0[k].mean():5.1f}%  happened {100 * y[k].mean():5.1f}%  of {k.sum()}")

print("6. The row 'trained on other encounters': what it shows when no whale answers, 40 made-up seas (cycles dealt)")
G = []
for i in range(40):
    g = np.random.default_rng(500 + i)
    G.append([c.rule(c.Table(c.world(W, g), by=by), g, 40, 500) for by in ("group", "block")])
for k, n in enumerate(("other encounters", "other dates")):
    v = [q[k] for q in G]
    print(f"  trained on {n:17s} own forecast wrong in {np.mean([q['own wrong'] for q in v]):.1f} of 100, gain {np.mean([q['gain'] for q in v]):+.1f}% ({np.percentile([q['gain'] for q in v], 5):+.1f} to {np.percentile([q['gain'] for q in v], 95):+.1f}), help 'seen' in {np.mean([q['seen'] if 'seen' in q else q['p'] <= .025 and q['range'][0] > 0 for q in v]):.0%}")
