#!/usr/bin/env python3
"""Checks chosen after the score. python3 -I after.py HOURLY_CSV WORK GOA_REPORTS"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visits as v
import read_plots as rp

D = v.Data(sys.argv[1], sys.argv[2]); GOA = [k for k in v.SITES if k != 'QC']
V = {k: v.visits(b) for k, b in D.bars.items()}
year = lambda t: (v.EPOCH + v.dt.timedelta(hours=t)).year
rows, _ = v.measure(D.s, D.kw, V, only=GOA)


def line(name, r, seed=1):
    q = v.verdict(r, np.random.default_rng(seed)); n = sum(1 for x in r if x[3])
    print(f'{name:58s} visits {n:3d} missing {q[1]:+.3f} ({q[2]:+.3f} to {q[3]:+.3f}) mirror {q[4]:+.3f}  {q[0]}')


print('1. How firm is the upper end? 40 seeds of 1,000 draws')
u = [np.percentile(v.boot(rows, np.random.default_rng(s))[0], 97.5) for s in range(40)]
print(f'   upper end {min(u):.3f} to {max(u):.3f}, below .25 in {sum(x < .25 for x in u)} of 40')
b = {}
for r in rows: b.setdefault((r[0], r[1] // 4), []).append(r)
line('   blocks of four weeks instead of one', [(r[0], r[1] // 4, *r[2:]) for r in rows])
print('2. Parts')
line('   Kenai slope only', [r for r in rows if r[0] == 'CB'])
for a, z in ((2011, 2012), (2013, 2015), (2017, 2018), (2019, 2019)): line(f'   {a} to {z}', [r for r in rows if a <= year(r[2]) <= z])
line('   without 2017-2019, whose drawing is the coarsest', [r for r in rows if year(r[2]) < 2016])
dur = {(k, int(x[0])): x[1] - x[0] for k in V for x in V[k]}
line('   visits of 1 h or more', [r for r in rows if dur[r[0], r[2]] >= 1]); line('   visits under 1 h', [r for r in rows if dur[r[0], r[2]] < 1])
line('   May to August', [r for r in rows if 5 <= (v.EPOCH + v.dt.timedelta(hours=r[2])).month <= 8]); line('   September to April', [r for r in rows if not 5 <= (v.EPOCH + v.dt.timedelta(hours=r[2])).month <= 8])
print('3. Other settings of the comparison')
for nm, val in (('NEAR', 15), ('HOURS', 12), ('QUIET', 24), ('KEEP', 1), ('KEEP', 6)):
    old = getattr(v, nm); setattr(v, nm, val); VV = {k: v.visits(b) for k, b in D.bars.items()}
    line(f'   {nm} {old} -> {val}', v.measure(D.s, D.kw, VV, only=GOA)[0]); setattr(v, nm, old)
print('4. All visits, no condition on the hours before: clicks around the first call (hour 0) at the Kenai slope,\n   against the same hours 2 to 30 days away with no killer whale within a day')
s = D.s['CB']; kw = D.kw['CB']; far = ~v.near(kw, -24, 24); rng = np.random.default_rng(3)
edges = [(-72, -49), (-48, -25), (-24, -13), (-12, -7), (-6, -4), (-3, -1), (0, 0), (1, 3), (4, 6), (7, 12), (13, 24), (25, 48), (49, 72)]
W = {}; tab = []
for a, *_ in V['CB']:
    r = int(a); row = []
    for lo, hi in edges:
        x = s[r + lo:r + hi + 1]; c = [s[r + 24 * d + lo:r + 24 * d + hi + 1] for d in range(-30, 31) if abs(d) > 1 and far[r + 24 * d + (lo + hi) // 2]]
        c = [np.nanmean(q) for q in c if np.isfinite(q).any()]
        row.append((np.nanmean(x), np.mean(c)) if np.isfinite(x).any() and len(c) > 4 else (np.nan, np.nan))
    tab.append(row); W.setdefault(r // 168, []).append(len(tab) - 1)
tab = np.array(tab); wk = list(W.values())
pick = [np.concatenate([wk[i] for i in rng.integers(0, len(wk), len(wk))]) for _ in range(1000)]
for j, (lo, hi) in enumerate(edges):
    f = lambda i: np.nansum(tab[i, j, 0]) / np.nansum(tab[i, j, 1])
    z = np.percentile([f(i) for i in pick], [2.5, 97.5]); print(f'   hours {lo:+3d} to {hi:+3d}: share {np.nanmean(tab[:, j, 0]):.3f} against {np.nanmean(tab[:, j, 1]):.3f}, ratio {f(slice(None)):.2f} ({z[0]:.2f} to {z[1]:.2f})')
print('5. Sperm whale clicks as the analysts drew them by eye, same page as the killer whales (Kenai slope)')
s2 = np.full(D.n, np.nan); fine = {}
for rep, page, n, key, move in (('MPLTM538-2012', 39, 1, 'g538', None), ('MPLTM546-2013', 62, 1, 'g546c', None), ('MPLTM551-2014', 79, 1, 'g551c', None), ('MPLTM646-2020', 41, 0, 'g646c', (138., 725.2, 53 - 1.3804 * 1.4, 1.3804))):
    a = rp.load(sys.argv[2], (sys.argv[3],), rep, page, n); x0, x24, y0, st, d0, da, db = rp.AXES[key]
    if move: x0, x24, y0, st = move
    R = a[..., 0]; m = (a[..., 2] - np.maximum(R, a[..., 1]) >= 14) & (R < 130); pp = (x24 - x0) / 24
    for i in range((da - d0).days, (db - d0).days + 1):
        y = int(round(y0 + st * i)); t0 = int(v.hour(v.dt.datetime.combine(d0, v.dt.time()))) + 24 * i
        if not 0 <= y < len(m) or np.isnan(D.s['CB'][t0:t0 + 24]).all(): continue
        for h in range(24): s2[t0 + h] = m[y, int(round(x0 + h * pp)) + 1:int(round(x0 + (h + 1) * pp))].mean()
        for q in range(96): fine[t0 * 4 + q] = m[y, int(round(x0 + q * pp / 4)) + (q % 4 == 0):max(int(round(x0 + (q + 1) * pp / 4)), int(round(x0 + q * pp / 4)) + 2)].mean()
S = dict(D.s); S['CB'] = s2; line('   planned rule on these marks', v.measure(S, D.kw, V, only=['CB'])[0])
print('6. Quarter hours around the first call, same marks: visits with sperm whales drawn in the hour before (hiding possible)')
f = np.full(D.n * 4, np.nan)
for k, x in fine.items(): f[k] = x
sel = [int(a * 4) for a, *_ in V['CB'] if np.nansum(f[int(a * 4) - 4:int(a * 4)]) > 0]
kq = np.repeat(~v.near(kw, -12, 6), 4)
out = []
for q in sel:
    c = [q + 96 * d + 4 * h for d in range(-30, 31) for h in range(-2, 3) if abs(d) > 1 and 0 < q + 96 * d < len(f) - 60]
    lev = np.nanmean(f[q - 4:q]); c = [i for i in c if kq[i] and abs(np.nanmean(f[i - 4:i]) - lev) <= .25 and np.nansum(f[i - 4:i]) > 0]
    if len(c) >= 5: out.append(([np.nanmean(f[q + 4 * h:q + 4 * h + 4]) for h in range(6)], [np.mean([np.nanmean(f[i + 4 * h:i + 4 * h + 4]) for i in c]) for h in range(6)]))
o = np.array(out)
for h in range(6): print(f'   {60 * h:3d} to {60 * h + 60} min after the first call: {np.nanmean(o[:, 0, h]):.2f} against {np.nanmean(o[:, 1, h]):.2f} ({len(o)} visits)')
