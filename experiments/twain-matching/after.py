#!/usr/bin/env python3
"""Checks chosen AFTER the score. python3 -I after.py TIMELINE (keep twain.py beside it)."""
import importlib.util
import math
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("twain", pathlib.Path(__file__).with_name("twain.py"))
tw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tw)

rng = np.random.default_rng(99)
x, y = (np.array(v, float) for v in zip(*tw.FIG4C))
ph = np.array(tw.PHASE)
OPEN = np.array(tw.FROM_BROADCAST)
keep = np.ones(27, bool)
keep[OPEN] = False


def ranks(v):
    v = np.asarray(v, float)
    return np.array([(v < a).sum() + ((v == a).sum() + 1) / 2 for a in v])


def simple(x, y, ph, f=np.log, perm=19999):
    """Only the phase averages taken out. Own arithmetic, not that of twain.py."""
    a, b = f(x).astype(float), f(y).astype(float)
    for p in np.unique(ph):
        a[ph == p] -= a[ph == p].mean()
        b[ph == p] -= b[ph == p].mean()
    d = math.sqrt(sum(a * a) * sum(b * b))
    r = sum(a * b) / d
    hi = lo = 1
    idx = [np.where(ph == p)[0] for p in np.unique(ph)]
    for _ in range(perm):
        c = b.copy()
        for i in idx:
            c[i] = b[rng.permutation(i)]
        s = (a @ c) / d
        hi += s >= r - 1e-12
        lo += s <= r + 1e-12
    return r, hi / (perm + 1), lo / (perm + 1)


def show(name, t):
    print(f"{name:<58} r {t[0]:+.2f}  upper p {t[1]:.4f}  lower p {t[2]:.4f}")


print("1. Second reckoning of the planned number, by regression coefficients")
lx, ly = np.log(x), np.log(y)
tr = np.r_[np.arange(14) - 6.5, np.arange(13) - 6.]
M = np.c_[lx, ph == 1, ph == 2, tr * (ph == 1), tr * (ph == 2), np.r_[ly.mean(), ly[:-1]]].astype(float)
beta, rss = np.linalg.lstsq(M, ly, rcond=None)[:2]
t2 = beta[0] ** 2 / (rss[0] / (27 - 6) * np.linalg.inv(M.T @ M)[0, 0])
print(f"   slope {beta[0]:+.2f}, partial r {math.copysign(math.sqrt(t2 / (t2 + 21)), beta[0]):+.2f}")

print("2. Fewer corrections")
show("   only phase averages, logarithms", simple(x, y, ph))
show("   only phase averages, ranks", simple(x, y, ph, ranks))
show("   the same without pairs 1, 15, 21, logarithms", simple(x[keep], y[keep], ph[keep]))
show("   the same without pairs 1, 15, 21, ranks", simple(x[keep], y[keep], ph[keep], ranks))
show("   phase 1 without pair 1, logarithms", simple(x[1:14], y[1:14], ph[1:14]))
k2 = keep.copy(); k2[:14] = False
show("   phase 2 without pairs 15 and 21, logarithms", simple(x[k2], y[k2], ph[k2]))

print("3. Planned number with one pair left out")
o = []
for i in range(27):
    k = np.arange(27) != i
    v, r, up, lo, _ = tw.rule(x[k], y[k], ph[k], rng, 4999)
    o.append((r, i + 1, v))
print("   lowest", [f"pair {i}: {r:+.2f} {v}" for r, i, v in sorted(o)[:3]])
print("   highest", [f"pair {i}: {r:+.2f} {v}" for r, i, v in sorted(o)[-3:]])

print("4. Planned number without each of the three pairs, alone and in twos")
for d in ([0], [14], [20], [0, 14], [0, 20], [14, 20]):
    k = np.ones(27, bool); k[d] = False
    v, r, up, lo, _ = tw.rule(x[k], y[k], ph[k], rng, 4999)
    print(f"   without {[i + 1 for i in d]}: r {r:+.2f}, upper p {up:.3f}, lower p {lo:.3f}, {v}")

print("5. Silence counted from HER last call, also when a played call lay in between")
ev = tw.timeline(sys.argv[1])
T = {n: t for t, n in ev}
x5, y5, p5 = x.copy(), y.copy(), ph.copy()
x5[14], x5[20] = T["E20"] - T["T15"], T["E27"] - T["T22"]
print(f"   pair 15: {x5[14]:.0f} s, pair 21: {x5[20]:.0f} s; pair 1 out, she had not called yet")
v, r, up, lo, _ = tw.rule(x5[1:], y5[1:], p5[1:], rng, 19999)
print(f"   r {r:+.2f}, upper p {up:.4f}, lower p {lo:.4f}, {v}")

print("6. Do the people follow HER? Her delay against their next silence (only when it starts at her call)")
i = [j for j in range(26) if j + 1 not in (14, 20) and ph[j] == ph[j + 1]]
show("   phase averages out, logarithms", simple(y[i], x[np.array(i) + 1], ph[i]))
print(f"   pairs used: {len(i)}")

print("7. Made-up sessions: how often leaving out pairs that begin with a broadcast gives r of -0.77 or less")
target = tw.rule(x[keep], y[keep], ph[keep], rng, 99)[1]


def session2(whale):
    """As twain.session with steady people, but says which pairs begin at a call of hers."""
    g = rng.standard_normal
    t, before, own, last, out, d = 43., 26., False, None, [], g()
    while t < 1150:
        p = 1 if t < 413 else 2
        s = .45 if p == 1 else .75
        d = .8 * d + .6 * g()
        if whale == "clock":
            n = (last if last is not None else t) + (22 if p == 1 else 25) * math.exp(.35 * (.8 * d + .6 * g()))
            while n <= t:
                n += .5
        else:
            n = t + 11 * math.exp(s * (.8 * d + .6 * g()))
        wait = 30 * math.exp(.2 * g())
        if n - t > wait:
            before, own, t = wait, False, t + wait
            continue
        if n - t >= 2 and own:
            out.append((round(before), max(1, round(n - t)), p))
        last = n
        before, own = 10.5 * math.exp((.2 if p == 1 else .4) * g()), True
        t = n + before
    return (np.array(v, float) for v in zip(*out))


for whale in ("own delay, drifting", "clock"):
    c = low = m = 0
    while m < 2000:
        a, b, p = session2(whale)
        if not tw.usable(a, b, p):
            continue
        v, r, *_ = tw.rule(a, b, p, rng, 399)
        m += 1; c += v == "opposite"; low += r <= target
    print(f"   {whale:<20} 'opposite' {c / m:.3f}, r at or below {target:+.2f}: {low / m:.4f}")

print("8. A steadier beat: 24 answers to the real silences (pairs 1, 15, 21 out), 2,000 made-up whales each")
xx, pp = x[keep], ph[keep]
for spread in (.15, .20, .25, .30, .35):
    rr = []
    while len(rr) < 2000:
        c = np.where(pp == 1, 22, 25) * np.exp(spread * rng.standard_normal(24))
        for _ in range(200):                      # she calls after the played call, by the choice of the pairs
            bad = c - xx < 2
            if not bad.any():
                break
            c[bad] = (np.where(pp == 1, 22, 25) * np.exp(spread * rng.standard_normal(24)))[bad]
        rr.append(tw.link(xx, np.maximum(np.round(c - xx), 2), pp, rng, 1)[0])
    print(f"   beat with scatter {spread:.2f}: middle r {np.median(rr):+.2f}, at or below {target:+.2f} in {np.mean(np.array(rr) <= target):.3f}")
both = np.log(x[keep] + y[keep])
print("   scatter of the logarithm of her own call-to-call time in the 24 exchanges: phase 1 "
      f"{both[pp == 1].std(ddof=1):.2f}, phase 2 {both[pp == 2].std(ddof=1):.2f}; middle {np.median((x + y)[keep]):.0f} s")
